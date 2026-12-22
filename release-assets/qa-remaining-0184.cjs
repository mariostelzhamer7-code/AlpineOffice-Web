const fs=require('fs'),path=require('path'),http=require('http'),assert=require('node:assert/strict');
const {chromium}=require('playwright-core'),JSZip=require('jszip');
const root=path.resolve(process.argv[2]||'site/dist'),out=path.resolve('qa-results'),files=path.resolve('qa-input'),base='https://www.easy4me.info/downloads/workfiles/';
fs.mkdirSync(out,{recursive:true});fs.mkdirSync(files,{recursive:true});
const sources=[
 ['Kundenwerbung','m3/M3_Grundlagen/11a_Kundenwerbung.docx'],['Kundenadressen','m3/M3_Grundlagen/11a_Kundenadressen.docx'],['Partyeinladung','m3/M3_Grundlagen/11a_Partyeinladung.docx'],['Partygaeste','m3/M3_Grundlagen/11a_Partygaeste.docx'],
 ['Angebot','tests/TX_Test-1/Angebot.docx'],['KundenadressenXlsx','tests/TX_Test-1/Kundenadressen.xlsx'],['Geschaeftsbrief','tests/TX_Test-2/Geschaeftsbrief.docx'],['Kundenadressen2','tests/TX_Test-2/Kundenadressen2.xlsx'],['Preisliste','tests/TX-Test-3/Preisliste.docx'],['Adressen','tests/TX-Test-3/Adressen.docx'],['Matterhorn','m3/1_Matterhorn/01_Matterhorn.docx'],['Zermatt','m3/1_Matterhorn/01_Zermatt.docx']];
const mime={'.js':'text/javascript','.css':'text/css','.html':'text/html','.json':'application/json','.webmanifest':'application/manifest+json','.png':'image/png','.webp':'image/webp','.jpg':'image/jpeg','.svg':'image/svg+xml','.txt':'text/plain'};
const report=[],sourceStatus=new Map();function result(name,state,detail){report.push({name,state,detail});console.log('QA '+state+' '+name+' | '+detail);fs.writeFileSync(path.join(out,'report.json'),JSON.stringify(report,null,2))}
async function acquire(){await Promise.all(sources.map(async([name,remote])=>{const dest=path.join(files,name+path.extname(remote));try{const res=await fetch(base+remote,{signal:AbortSignal.timeout(20000),headers:{'User-Agent':'AlpineOffice compatibility QA'}});if(!res.ok)throw Error('HTTP '+res.status);const data=Buffer.from(await res.arrayBuffer());if(data.length>25e6||data.subarray(0,2).toString()!=='PK')throw Error('not Office ZIP');fs.writeFileSync(dest,data);sourceStatus.set(name,dest)}catch(e){sourceStatus.set(name,null);result('Quelle '+name,'SKIP',String(e.message).slice(0,160))}}))}
const server=http.createServer((req,res)=>{const u=new URL(req.url,'http://127.0.0.1'),file=path.resolve(root,'.'+u.pathname.replace(/^\/AlpineOffice-Web\//,'/')+(u.pathname.endsWith('/')?'index.html':''));if(!file.startsWith(root+path.sep)||!fs.existsSync(file)||fs.statSync(file).isDirectory()){res.writeHead(404);res.end();return}res.setHeader('content-type',mime[path.extname(file)]||'application/octet-stream');fs.createReadStream(file).pipe(res)});
let browser,url;
async function run(name,fn){let ctx,pg,errors=[];const start=Date.now();try{ctx=await browser.newContext({viewport:{width:1440,height:940},locale:'de-AT',acceptDownloads:true});pg=await ctx.newPage();pg.setDefaultTimeout(9000);pg.on('pageerror',err=>errors.push(err.message));await pg.exposeFunction('qaNotice',s=>{if(s)console.log('QA NOTICE '+name+' | '+s)});await pg.addInitScript(()=>{document.addEventListener('DOMContentLoaded',()=>{let prev='';const scan=()=>{const t=document.querySelector('#notice')?.innerText;if(t&&t!==prev){prev=t;window.qaNotice(t)}};new MutationObserver(scan).observe(document.body,{subtree:true,childList:true,characterData:true});scan()})});await pg.goto(url);await pg.getByText('Vorschau 0.1.84',{exact:true}).waitFor();const val=await fn(pg,ctx);assert.deepEqual(errors,[],'browser errors');result(name,'PASS',String(val||'')+' ('+(Date.now()-start)+' ms)')}catch(e){result(name,'FAIL',String(e.stack||e).slice(0,500)+' | UI: '+(pg?await pg.locator('#notice').innerText().catch(()=>'?'):'?'));if(pg)await pg.screenshot({path:path.join(out,'failure-'+name.replace(/[^a-zA-Z0-9]/g,'-')+'.png')}).catch(()=>{})}finally{await ctx?.close()}}
const btn=(p,name)=>p.getByRole('button',{name,exact:true}),tab=(p,name)=>p.getByRole('navigation',{name:'Menüband'}).getByRole('button',{name,exact:true}).click(),ed=p=>p.getByRole('textbox',{name:'Dokumenttext'}),dialog=p=>p.getByRole('dialog'),close=p=>btn(p,'Dialog schließen').click();
async function create(p){await btn(p,'AlpineWriter Textverarbeitung').click();await ed(p).waitFor()}
async function openFile(p,file){if(await ed(p).count())await p.getByRole('navigation',{name:'Suite-Navigation'}).getByRole('button',{name:'Startseite',exact:true}).click();const [chooser]=await Promise.all([p.waitForEvent('filechooser'),p.getByRole('navigation',{name:'Suite-Navigation'}).getByRole('button',{name:'Öffnen',exact:true}).click()]);await chooser.setFiles(file);await ed(p).waitFor({timeout:20000});await p.waitForFunction(()=>document.querySelector('.paper.rich')?.innerText.trim().length>0,{},{timeout:20000})}
async function download(p,name,filename){const loc=name==='LibreOffice-Datei (.odt)'?p.getByRole('button',{name:/LibreOffice-Datei \(\.odt\)/}):btn(p,name);const [dl]=await Promise.all([p.waitForEvent('download',{timeout:30000}),loc.click()]);const dest=path.join(out,filename);await dl.saveAs(dest);assert.ok(fs.statSync(dest).size>500);return dest}
async function zip(file){return JSZip.loadAsync(fs.readFileSync(file))}
const xml=async(z,f)=>{assert.ok(z.file(f),f);return z.file(f).async('string')};
const normalize=s=>s.replace(/\u00ad/g,'').replace(/\s+/gu,' ').trim();
const metrics=p=>ed(p).evaluate(x=>({text:(x.textContent||'').replace(/\u00ad/g,'').replace(/\s+/gu,' ').trim(),tables:x.querySelectorAll('table').length,images:x.querySelectorAll('img').length,blocks:x.children.length}));
async function seed(p,html){await ed(p).evaluate((x,markup)=>{x.innerHTML=markup;x.dispatchEvent(new Event('input',{bubbles:true}))},html)}
async function select(p,selector){await ed(p).evaluate((x,selector)=>{const node=x.querySelector(selector);if(!node)throw Error('missing test selector '+selector);x.focus();const range=document.createRange();range.selectNodeContents(node);const sel=getSelection();sel.removeAllRanges();sel.addRange(range);document.dispatchEvent(new Event('selectionchange'))},selector)}
async function main(){
 const acquired=acquire();await new Promise(r=>server.listen(0,'127.0.0.1',r));url='http://127.0.0.1:'+server.address().port+'/AlpineOffice-Web/';
 browser=await chromium.launch({executablePath:process.env.CHROME_PATH||'/usr/bin/google-chrome',headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});




 await acquired;
 for(const [docId,sourceId] of [['Kundenwerbung','Kundenadressen'],['Partyeinladung','Partygaeste'],['Angebot','KundenadressenXlsx'],['Geschaeftsbrief','Kundenadressen2'],['Preisliste','Adressen']]){
 await run('Original-Seriendruck '+docId,async(p)=>{
  assert.ok(sourceStatus.get(docId)&&sourceStatus.get(sourceId),'Quelldateien');
  await openFile(p,sourceStatus.get(docId));const original=await metrics(p);
  await tab(p,'Sendungen');await btn(p,'Empfänger auswählen').click();
  await p.getByLabel('Empfängerliste (CSV, TSV, DOCX oder XLSX)').setInputFiles(sourceStatus.get(sourceId));
  const field=p.getByRole('combobox',{name:'Serienbrieffeld'}),records=p.getByRole('combobox',{name:'Datensatz'});
  await field.waitFor();const cols=await field.locator('option').allTextContents();const n=await records.locator('option').count();assert.ok(cols.length>=2&&n>=2,'Spalten und Empfänger');
  await close(p);await ed(p).evaluate(x=>{const el=document.createElement('p');el.setAttribute('data-qa-address','1');el.innerHTML='<br>';x.prepend(el);x.dispatchEvent(new Event('input',{bubbles:true}));x.focus();const r=document.createRange();r.selectNodeContents(el);r.collapse(true);getSelection().removeAllRanges();getSelection().addRange(r);document.dispatchEvent(new Event('selectionchange'))});
  await btn(p,'Seriendruckfeld einfügen').click();await field.selectOption(cols[0]);await btn(p,'Feld einfügen').click();assert.ok((await ed(p).innerText()).includes('{{'+cols[0]+'}}'),'UI Feld eingefügt');
  // Replace only the isolated test-field paragraph using the real address-block command.
  await ed(p).evaluate((x,token)=>{const a=[...x.querySelectorAll('p,div')].find(el=>el.textContent.trim()===token);if(!a)throw Error('test field paragraph not found');x.focus();const r=document.createRange();r.selectNodeContents(a);getSelection().removeAllRanges();getSelection().addRange(r);document.dispatchEvent(new Event('selectionchange'))},'{{'+cols[0]+'}}');
  await btn(p,'Adressblock').click();await p.getByLabel('Adressblock-Vorlage').fill(cols.map(c=>'{{'+c+'}}').join('\n'));await dialog(p).getByRole('button',{name:'Einfügen',exact:true}).click();
  for(const col of cols)assert.ok((await ed(p).innerText()).includes('{{'+col+'}}'),'Adressfeld im Dokument');
  await p.waitForTimeout(500);
  await btn(p,'Vorschau Ergebnisse').click();const preview=p.getByLabel('Serienbriefvorschau');await records.selectOption({value:'0'});const first=(await preview.textContent()).split('\n').map(s=>s.trim()).filter(Boolean);await records.selectOption({value:'1'});const second=(await preview.textContent()).split('\n').map(s=>s.trim()).filter(Boolean);
  const diagnostic=await ed(p).evaluate(x=>{const w=document.createTreeWalker(x,NodeFilter.SHOW_TEXT);let nodes=0,whole=0,fragments=0;while(w.nextNode()){const v=w.currentNode.data;nodes++;whole+=(v.match(/\{\{[^{}]+\}\}/g)||[]).length;if(v.includes('{{')||v.includes('}}'))fragments++}return {nodes,whole,fragments,visible:(x.innerText.match(/\{\{[^{}]+\}\}/g)||[]).length}});console.log('QA MERGE DIAGNOSTIC '+docId+' '+JSON.stringify({columns:cols.length,recordCount:n,index:await records.inputValue(),previewTokens:first.join('').match(/\{\{[^{}]+\}\}/g)?.length||0,secondTokens:second.join('').match(/\{\{[^{}]+\}\}/g)?.length||0,diagnostic,previewChars:first.join('').length,secondChars:second.join('').length}));
  assert.notDeepEqual(first,second,'unterschiedliche Datensätze');assert.ok(!first.join('').includes('{{')&&!second.join('').includes('{{'),'Platzhalter ersetzt');
  await p.getByLabel('Von Datensatz').fill('1');await p.getByLabel('Bis Datensatz').fill('2');
  const f=await download(p,'Auswahl als DOCX',docId+'-QA.docx');const z=await zip(f);const x=await xml(z,'word/document.xml');assert.doesNotMatch(x,/\{\{/);assert.match(x,/<w:br/);
  const pages=await download(p,'Auswahl als PDF speichern',docId+'-QA.pdf');assert.equal(fs.readFileSync(pages).subarray(0,5).toString(),'%PDF-');
  await close(p);await openFile(p,f);assert.ok((await metrics(p)).text.length>=original.text.length,'Originaltext erhalten');return n+' Empfänger, '+cols.length+' Felder; UI-Feldeinfügung, zwei Datensätze, DOCX und PDF geprüft; separate Adress-Testzeilen, keine vollständige Aufgabenbewertung';
 });
 }
 await run('Matterhorn – Zermatt übertragen und Tabellenzeile ergänzen',async(p,ctx)=>{
 await ctx.grantPermissions(['clipboard-read','clipboard-write']);await openFile(p,sourceStatus.get('Zermatt'));await tab(p,'Start');
 await ed(p).evaluate(x=>{x.focus();const r=document.createRange();r.selectNodeContents(x);getSelection().removeAllRanges();getSelection().addRange(r);document.dispatchEvent(new Event('selectionchange'))});await btn(p,'Kopieren').click();
 const clip=await p.evaluate(async()=>{const items=await navigator.clipboard.read();return items.flatMap(i=>i.types)});assert.ok(clip.includes('text/html'),'formatierte Zwischenablage');
 await openFile(p,sourceStatus.get('Matterhorn'));await ed(p).evaluate(x=>{x.focus();const r=document.createRange();r.selectNodeContents(x);r.collapse(false);getSelection().removeAllRanges();getSelection().addRange(r);document.dispatchEvent(new Event('selectionchange'))});
 await p.keyboard.press('End');await p.keyboard.press('Control+Enter');await p.keyboard.press('Control+v');await ed(p).locator('table').waitFor();
 const count=await ed(p).locator('table tr').count();assert.ok(count>=2);await select(p,'table tr:last-child td:first-child');await tab(p,'Einfügen');await btn(p,'Tabellenwerkzeuge').click();await btn(p,'Zeile darunter einfügen').click();assert.equal(await ed(p).locator('table tr').count(),count+1);await select(p,'table tr:last-child td:first-child');await p.keyboard.insertText('Einwohner');await select(p,'table tr:last-child td:nth-child(2)');await p.keyboard.insertText('ca. 6000');await tab(p,'Start');const f=await download(p,'Word-Datei (.docx)','Matterhorn-Zermatt-QA.docx');await openFile(p,f);assert.match(await ed(p).locator('table').innerText(),/6000/);assert.match(await ed(p).innerText(),/Matterhorn/);return 'Originaldateien mit Zwischenablage zusammengeführt und dritte Tabellenzeile gespeichert';
 });
 const summary=report.reduce((a,x)=>(a[x.state]=(a[x.state]||0)+1,a),{});console.log('QA SUMMARY '+JSON.stringify(summary));if(summary.FAIL)process.exitCode=1;
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{await browser?.close();server.close()});
