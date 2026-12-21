/* Development QA only: isolated localhost, dummy documents, no user files. */
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path'),assert=require('node:assert/strict');
const root=path.resolve(process.argv[2]||'site/dist');
const MIME={'.js':'text/javascript','.css':'text/css','.html':'text/html','.webmanifest':'application/manifest+json','.png':'image/png','.webp':'image/webp','.txt':'text/plain','.dic':'text/plain','.aff':'text/plain'};
const tabs=['Datei','Start','Einfügen','Entwurf','Layout','Referenzen','Sendungen','Überprüfen','Ansicht','Hilfe'];
const img='data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a0uUAAAAASUVORK5CYII=';
const baseline='<h1>Testüberschrift</h1><p>Alpine Testtext für die Prüfung.</p><p>Rosen, Nelken, Tulpen</p><p>Ich gehst zum Haus. Feler Feler.</p><table style="width:60%"><tbody><tr><td>2</td><td>3</td></tr><tr><td>5</td><td>7</td></tr></tbody></table><p><img alt="Testbild" src="'+img+'" style="width:3cm;height:3cm"></p>';
const results=[],functional=[];
const out=(tab,name,status,detail)=>{const r={tab,name,status,detail:String(detail||'').slice(0,200)};results.push(r);console.log('AUDIT '+JSON.stringify(r))};
const run=async(name,fn)=>{try{await fn();functional.push({name,status:'PASS'});console.log('CHECK PASS '+name)}catch(e){let detail=String(e.message).slice(0,250);functional.push({name,status:'FAIL',detail});console.log('CHECK FAIL '+name+' '+detail)}};
(async()=>{
const server=http.createServer((req,res)=>{const u=new URL(req.url,'http://127.0.0.1'),f=path.resolve(root,'.'+u.pathname);let full=u.pathname==='/'?path.join(root,'index.html'):f;if(!full.startsWith(root+path.sep)||!fs.existsSync(full)||fs.statSync(full).isDirectory()){res.writeHead(404);res.end();return}res.setHeader('content-type',MIME[path.extname(full)]||'application/octet-stream');fs.createReadStream(full).pipe(res)});
await new Promise(r=>server.listen(0,'127.0.0.1',r));const url='http://127.0.0.1:'+server.address().port+'/';
const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
try {
const context=await browser.newContext({viewport:{width:1440,height:900},locale:'de-AT',acceptDownloads:true,permissions:['clipboard-read','clipboard-write']});let page=await context.newPage();page.setDefaultTimeout(2500);let errors=[],downloads=[],choosers=[];
page.on('pageerror',err=>errors.push(err.message));page.on('download',d=>downloads.push(d));page.on('filechooser',c=>choosers.push(c));page.on('dialog',d=>d.dismiss());
await page.addInitScript(()=>{window.print=()=>document.body.dataset.auditPrint='yes';});
const btn=n=>page.getByRole('button',{name:n,exact:true}),ribbon=n=>page.getByRole('navigation',{name:'Menüband'}).getByRole('button',{name:n,exact:true}).click(),ed=()=>page.getByRole('textbox',{name:'Dokumenttext'}),dialog=()=>page.getByRole('dialog');
async function newDoc(){if(await dialog().count())await page.keyboard.press('Escape').catch(()=>{});await page.getByRole('navigation',{name:'Suite-Navigation'}).getByRole('button',{name:'Startseite'}).click();await btn('AlpineWriter Textverarbeitung').click();await ed().waitFor()}
async function setup(name=''){await ed().evaluate((el,{html,name})=>{el.innerHTML=html;el.dispatchEvent(new Event('input',{bubbles:true}));el.focus();let target=/Zeile|Spalte|Zellen|Tabellenkopf|Tabellenformel|Tabelle sortieren|Tabelle in Text|AutoAnpassen|Tabellenformatierung|Formeln aktualisieren/.test(name)?el.querySelector('td'):el.querySelectorAll('p')[0];if(/Bild formatieren|Bild verschieben|Bildformatvorlagen|Textumfluss|Bild bearbeiten|Bilder auswählen/.test(name)){el.querySelector('img').click();return}let q=document.createRange();q.selectNodeContents(target);if(/einfügen|Textbox|Deckblatt|ClipArt|SmartArt|Formen|Diagramm|Seitenumbruch|Leere Seite|Trennlinie/.test(name)&&!name.includes('Text in Tabelle'))q.collapse(false);getSelection().removeAllRanges();getSelection().addRange(q);document.dispatchEvent(new Event('selectionchange'))},{html:baseline,name})}
async function controls(){return page.locator('.writer-toolbar').evaluate(el=>[...el.querySelectorAll('button,select,input:not([type=hidden])')].map((x,index)=>({index,tag:x.tagName,name:x.dataset.alpFileLabel||x.getAttribute('aria-label')||x.title||x.textContent.trim()||x.getAttribute('type')||'unbenannt',group:x.closest('[data-group]')?.dataset.group||'',popover:x.closest('[popover]')?.getAttribute('aria-label')||'',type:x.type||'',disabled:x.disabled||false,options:x.tagName==='SELECT'?[...x.options].map(z=>z.value):[]})))}
async function snapshot(){return page.evaluate(()=>{let e=document.querySelector('[aria-label="Dokumenttext"]'),s=document.querySelector('.workspace'),d=document.querySelector('dialog[open]');return {editor:e?e.innerHTML:'',paper:e?e.getAttribute('style')+'|'+e.className+'|'+e.getAttribute('data-marks')+'|'+e.getAttribute('data-alp-grid')+'|'+e.spellcheck+'|'+e.lang:'',workspace:s?[...s.querySelectorAll('button[aria-pressed],button[aria-expanded]')].map(b=>b.getAttribute('aria-label')+':'+b.getAttribute('aria-pressed')+b.getAttribute('aria-expanded')).join('|'):'',status:[...document.querySelectorAll('[role=status]')].map(x=>x.textContent).join('|'),dialog:d?d.innerText.slice(0,500):'',view:document.querySelector('.work-body')?.innerText.slice(0,150)||'',print:document.body.dataset.auditPrint||'',activePop:[...document.querySelectorAll(':popover-open')].map(x=>x.getAttribute('aria-label'))}})}
await page.goto(url);await newDoc();
for(const tab of tabs){
 await ribbon(tab);const inventory=await controls();
 console.log('INVENTORY '+tab+' '+JSON.stringify(inventory.map(x=>x.name)));
 for(const item of inventory){
  let name=item.name;
  try{
   if(!await ed().count())await newDoc();
   if(await dialog().count())await page.keyboard.press('Escape');
   await ribbon(tab);await setup(name);
   // File tab may hide paper visually; the editor remains in DOM.
   const before=await snapshot(),ec=errors.length,dc=downloads.length,fc=choosers.length;
   if(item.popover){await btn(item.popover).click();}
   const control=page.locator('.writer-toolbar').locator('button,select,input:not([type=hidden])').nth(item.index);
   if(!await control.isEnabled()){out(tab,name,'DISABLED','Prerequisite or selected state');continue}
   if(item.tag==='SELECT'){let value=await control.inputValue();let option=item.options.find(v=>v!==value);if(option===undefined){out(tab,name,'NOT_APPLICABLE','No alternate option');continue}await control.selectOption(option)}
   else if(item.tag==='INPUT'){let typ=item.type;if(typ==='number'){let old=await control.inputValue();await control.fill(String(Number(old||0)+1));await control.press('Enter')}else{out(tab,name,'MANUAL','Input needs a specific fixture: '+typ);continue}}
   else await control.click({timeout:1800});
   await page.waitForTimeout(/(PDF|DOCX|Datei \(|Wörterbuch)/.test(name)?350:70);
   let after=await snapshot();
   if(errors.length>ec){out(tab,name,'ERROR',errors.slice(ec).join('; '))}
   else if(downloads.length>dc){let download=downloads.at(-1),file=await download.path();out(tab,name,fs.statSync(file).size>0?'DOWNLOAD':'ERROR',download.suggestedFilename()+' '+fs.statSync(file).size+' bytes')}
   else if(choosers.length>fc){out(tab,name,'CHOOSER','Dateiauswahl geöffnet');await choosers.at(-1).setFiles([]).catch(()=>{})}
   else if(after.dialog){out(tab,name,'DIALOG',after.dialog.replace(/\s+/g,' '))}
   else if(after.editor!==before.editor||after.paper!==before.paper||after.workspace!==before.workspace||after.view!==before.view||after.print!==before.print){out(tab,name,'CHANGED','Dokument oder sichtbarer Zustand verändert')}
   else if(after.activePop.length||after.status!==before.status){out(tab,name,'RESPONSE',after.status||after.activePop.join(','))}
   else {out(tab,name,'NO_EFFECT','Keine beobachtete Änderung; gezielte Prüfung nötig')}
  }catch(e){out(tab,name,'ERROR',e.message)}
  if(await dialog().count())await page.keyboard.press('Escape').catch(()=>{});
 }
 if(!await ed().count())await newDoc();
}
await newDoc();
async function setHtml(html,select=true){await ed().evaluate((el,{html,select})=>{el.innerHTML=html;el.dispatchEvent(new Event('input',{bubbles:true}));el.focus();let r=document.createRange();r.selectNodeContents(el.firstElementChild||el);if(!select)r.collapse(false);let s=getSelection();s.removeAllRanges();s.addRange(r);document.dispatchEvent(new Event('selectionchange'))},{html,select})}
async function close(){if(await dialog().count())await page.keyboard.press('Escape')}
await run('Fett, Kursiv, Unterstreichen und Schriftgröße',async()=>{await ribbon('Start');await setHtml('<p>Formatprobe</p>');await btn('Fett').click();assert.match(await ed().innerHTML(),/<b>|font-weight:\s*(bold|700)/i);await btn('Kursiv').click();assert.match(await ed().innerHTML(),/<i>|font-style:\s*italic/i);await btn('Unterstrichen').click();assert.match(await ed().innerHTML(),/<u>|text-decoration[^>]*underline/i)});
await run('Tabelle 4×3 einfügen',async()=>{await close();await setHtml('<p></p>',false);await ribbon('Einfügen');await btn('Tabelle einfügen').click();await btn('4 Spalten × 3 Zeilen').click();assert.equal(await ed().locator('tr').count(),3);assert.equal(await ed().locator('tr').first().locator('td').count(),4)});
await run('Seitenumbruch per Strg+Enter',async()=>{await close();await setHtml('<p>Erste Seite</p>',false);await ed().press('Control+Enter');assert.equal(await ed().locator('hr[data-page-break]').count(),1);await page.getByText('Seite 2',{exact:true}).waitFor()});
await run('Rechtschreibprüfung und alle Vorkommen ersetzen',async()=>{await close();await setHtml('<p>Feler Feler. Jänner. Ich gehst.</p>',false);await ed().press('F7');await page.getByText(/Ich gehst → Ich gehe/).waitFor();await btn('Deutsches Wörterbuch prüfen').click();await page.getByText('Feler (2×)',{exact:true}).waitFor({timeout:90000});let row=page.locator('.alp-proof-row').filter({hasText:'Feler (2×)'});await row.getByRole('button',{name:'Vorschläge'}).click();await row.getByRole('button',{name:'Fehler',exact:true}).click({timeout:90000});await row.getByRole('button',{name:'Alle ändern'}).click();assert.match(await ed().innerText(),/Fehler Fehler/);await close()});
await run('DOCX und ODT Roundtrip: Text, Tabelle, Seitenumbruch',async()=>{await close();await setHtml('<h1>QA Überschrift</h1><p><strong>QA fett</strong></p><table><tbody><tr><td>QA Zelle</td></tr></tbody></table><hr data-page-break><p>QA zweite Seite</p>',false);
 for(const [label,ext] of [['Word-Datei (.docx)','docx'],['LibreOffice-Datei (.odt)','odt']]){await ribbon('Datei');const dl=page.waitForEvent('download',{timeout:15000});await page.locator('.alp-file-action').filter({has:page.getByText(label,{exact:true})}).click();const d=await dl;const f=await d.path();assert.ok(fs.statSync(f).size>100);let copy=path.join(process.cwd(),'audit-roundtrip.'+ext);fs.copyFileSync(f,copy);const fc=page.waitForEvent('filechooser');await page.locator('.alp-file-action').filter({has:page.getByText('Öffnen',{exact:true})}).click();await (await fc).setFiles(copy);await ed().waitFor();assert.match(await ed().innerText(),/QA Überschrift/);assert.match(await ed().innerText(),/QA zweite Seite/);assert.match(await ed().innerText(),/QA Zelle/);assert.ok(await ed().locator('table').count());assert.ok(await ed().locator('strong,b,[style*="font-weight"]').count())}});
await run('Großes Dokument und Wiederherstellung nach Reload',async()=>{await close();await newDoc();let html=Array.from({length:300},(_,j)=>'<p>Absatz '+(j+1)+' · Ein längerer Testtext für die lokale Verarbeitung und automatische Seiteneinteilung.</p>').join('');let start=Date.now();await setHtml(html,false);await page.waitForTimeout(1200);assert.match(await ed().innerText(),/Absatz 300/);assert.ok(Date.now()-start<20000);await page.locator('.alp-work-save').click();await page.waitForTimeout(1000);let title=await page.locator('.work-title h1').innerText();await page.reload();await page.getByRole('navigation',{name:'Suite-Navigation'}).getByRole('button',{name:'Dateien'}).click();let row=page.getByRole('button',{name:title,exact:true}).first();await row.click();await ed().waitFor();assert.match(await ed().innerText(),/Absatz 300/)});
await run('Offline Neustart und neues Dokument',async()=>{await close();await page.evaluate(async()=>{await navigator.serviceWorker.ready});await page.waitForFunction(()=>!!navigator.serviceWorker.controller,{timeout:15000});await context.setOffline(true);try{await page.reload();await page.getByRole('navigation',{name:'Suite-Navigation'}).getByRole('button',{name:'Startseite'}).click();await btn('AlpineWriter Textverarbeitung').click();await ed().waitFor();await setHtml('<p>Offline Test</p>',false);assert.match(await ed().innerText(),/Offline Test/)}finally{await context.setOffline(false)}});
const count={};for(const r of results)count[r.status]=(count[r.status]||0)+1;console.log('AUDIT_SUMMARY '+JSON.stringify({total:results.length,count,functional}));fs.writeFileSync('writer-audit.json',JSON.stringify({results,functional},null,2));
}finally{await browser.close();server.close()}
})().catch(err=>{console.error(err);process.exit(1)});
