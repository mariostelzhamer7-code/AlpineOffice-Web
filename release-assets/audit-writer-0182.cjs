/* Development QA only: isolated localhost, dummy documents, no user files. */
const {chromium}=require('playwright-core'),fs=require('fs'),http=require('http'),path=require('path'),assert=require('node:assert/strict');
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
const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||'/usr/bin/google-chrome',headless:true,args:['--no-sandbox']});
try {
const context=await browser.newContext({viewport:{width:1440,height:900},locale:'de-AT',acceptDownloads:true,permissions:['clipboard-read','clipboard-write']});let page=await context.newPage();page.setDefaultTimeout(2500);let errors=[],downloads=[],choosers=[];
page.on('pageerror',err=>errors.push(err.message));page.on('download',d=>downloads.push(d));page.on('filechooser',c=>choosers.push(c));page.on('dialog',d=>d.dismiss());
await page.addInitScript(()=>{window.print=()=>document.body.dataset.auditPrint='yes';});
const btn=n=>page.getByRole('button',{name:n,exact:true}),ribbon=n=>page.getByRole('navigation',{name:'Menüband'}).getByRole('button',{name:n,exact:true}).click(),ed=()=>page.getByRole('textbox',{name:'Dokumenttext'}),dialog=()=>page.getByRole('dialog');
async function newDoc(){if(await dialog().count())await page.keyboard.press('Escape').catch(()=>{});await page.getByRole('navigation',{name:'Suite-Navigation'}).getByRole('button',{name:'Startseite'}).click();await btn('AlpineWriter Textverarbeitung').click();await ed().waitFor()}
async function setup(name=''){await ed().evaluate((el,{html,name})=>{el.innerHTML=html;el.dispatchEvent(new Event('input',{bubbles:true}));el.focus();let target=/Zeile|Spalte|Zellen|Tabellenkopf|Tabellenformel|Tabelle sortieren|Tabelle in Text|AutoAnpassen|Tabellenformatierung|Formeln aktualisieren/.test(name)?el.querySelector('td'):el.querySelectorAll('p')[0];if(/Bild formatieren|Bild verschieben|Bildformatvorlagen|Textumfluss|Bild bearbeiten|Bilder auswählen/.test(name)){el.querySelector('img').click();return}let q=document.createRange();q.selectNodeContents(target);if(/einfügen|Textbox|Deckblatt|ClipArt|SmartArt|Formen|Diagramm|Seitenumbruch|Leere Seite|Trennlinie/.test(name)&&!name.includes('Text in Tabelle'))q.collapse(false);getSelection().removeAllRanges();getSelection().addRange(q);document.dispatchEvent(new Event('selectionchange'))},{html:baseline,name})}
async function controls(){return page.locator('.writer-toolbar').evaluate(el=>[...el.querySelectorAll('button,select,input:not([type=hidden])')].map((x,index)=>({index,tag:x.tagName,name:x.dataset.alpFileLabel||x.getAttribute('aria-label')||x.title||x.textContent.trim()||x.getAttribute('type')||'unbenannt',group:x.closest('[data-group]')?.dataset.group||'',popover:x.closest('[popover]')?.getAttribute('aria-label')||'',type:x.type||'',disabled:x.disabled||false,options:x.tagName==='SELECT'?[...x.options].map(z=>z.value):[]})))}
async function snapshot(){return page.evaluate(()=>{let e=document.querySelector('[aria-label="Dokumenttext"]'),s=document.querySelector('.workspace'),d=document.querySelector('dialog[open]');return {editor:e?e.innerHTML:'',paper:e?e.getAttribute('style')+'|'+e.className+'|'+e.getAttribute('data-marks')+'|'+e.getAttribute('data-alp-grid')+'|'+e.spellcheck+'|'+e.lang:'',workspace:s?[...s.querySelectorAll('button[aria-pressed],button[aria-expanded]')].map(b=>b.getAttribute('aria-label')+':'+b.getAttribute('aria-pressed')+b.getAttribute('aria-expanded')).join('|'):'',status:[...document.querySelectorAll('[role=status]')].map(x=>x.textContent).join('|'),dialog:d?d.innerText.slice(0,500):'',view:document.querySelector('.work-body')?.innerText.slice(0,150)||'',print:document.body.dataset.auditPrint||'',activePop:[...document.querySelectorAll(':popover-open')].map(x=>x.getAttribute('aria-label'))}})}
await page.goto(url);await page.getByText('Vorschau 0.1.82',{exact:true}).waitFor();await newDoc();
for(const tab of (process.argv[3]?process.argv[3].split(','):tabs)){
 await ribbon(tab);const inventory=await controls();
 console.log('INVENTORY '+tab+' '+JSON.stringify(inventory.map(x=>x.name)));
 for(const item of inventory){
  let name=item.name;
  try{
   if(!await page.locator('[aria-label=Dokumenttext]').count())await newDoc();
   if(await dialog().count())await page.keyboard.press('Escape');
   await page.keyboard.press('Escape').catch(()=>{});
   await ribbon('Start');await setup(name);await ribbon(tab);
   // File tab may hide paper visually; the editor remains in DOM.
   const before=await snapshot(),ec=errors.length,dc=downloads.length,fc=choosers.length;
   if(item.popover){const parent=btn(item.popover);if(await parent.count()===1)await parent.click();}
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
 if(!await page.locator('[aria-label=Dokumenttext]').count())await newDoc();
}
const count={};for(const r of results)count[r.status]=(count[r.status]||0)+1;console.log('AUDIT_SUMMARY '+JSON.stringify({total:results.length,count,functional}));fs.writeFileSync('writer-audit-'+(process.argv[3]||'all')+'.json',JSON.stringify({results,functional},null,2));
}finally{await browser.close();server.close()}
})().catch(err=>{console.error(err);process.exit(1)});
