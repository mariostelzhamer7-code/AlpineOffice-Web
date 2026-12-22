const fs=require('fs'),path=require('path'),http=require('http'),assert=require('node:assert/strict');
const {chromium,firefox,webkit}=require('playwright-core'),JSZip=require('jszip');
const root=path.resolve(process.argv[2]||'site/dist'),out=path.resolve('qa-results'),files=path.resolve('qa-input'),base='https://www.easy4me.info/downloads/workfiles/';
fs.mkdirSync(out,{recursive:true});fs.mkdirSync(files,{recursive:true});
const sources=[];
const mime={'.js':'text/javascript','.css':'text/css','.html':'text/html','.json':'application/json','.webmanifest':'application/manifest+json','.png':'image/png','.webp':'image/webp','.jpg':'image/jpeg','.svg':'image/svg+xml','.txt':'text/plain'};
const report=[],sourceStatus=new Map();function result(name,state,detail){report.push({name,state,detail});console.log('QA '+state+' '+name+' | '+detail);fs.writeFileSync(path.join(out,'report.json'),JSON.stringify(report,null,2))}
async function acquire(){await Promise.all(sources.map(async([name,remote])=>{const dest=path.join(files,name+path.extname(remote));try{const res=await fetch(base+remote,{signal:AbortSignal.timeout(20000),headers:{'User-Agent':'AlpineOffice compatibility QA'}});if(!res.ok)throw Error('HTTP '+res.status);const data=Buffer.from(await res.arrayBuffer());if(data.length>25e6||data.subarray(0,2).toString()!=='PK')throw Error('not Office ZIP');fs.writeFileSync(dest,data);sourceStatus.set(name,dest)}catch(e){sourceStatus.set(name,null);result('Quelle '+name,'SKIP',String(e.message).slice(0,160))}}))}
let serverBlocked=false,blockedRequests=0;const server=http.createServer((req,res)=>{if(serverBlocked){blockedRequests++;req.socket.destroy();return}const u=new URL(req.url,'http://127.0.0.1'),file=path.resolve(root,'.'+u.pathname.replace(/^\/AlpineOffice-Web\//,'/')+(u.pathname.endsWith('/')?'index.html':''));if(!file.startsWith(root+path.sep)||!fs.existsSync(file)||fs.statSync(file).isDirectory()){res.writeHead(404);res.end();return}res.setHeader('content-type',mime[path.extname(file)]||'application/octet-stream');fs.createReadStream(file).pipe(res)});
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
 const engine=process.env.QA_ENGINE||'chromium';browser=await ({chromium,firefox,webkit}[engine]).launch({headless:true,...(engine==='chromium'?{executablePath:process.env.CHROME_PATH||'/usr/bin/google-chrome',args:['--no-sandbox','--disable-dev-shm-usage']}: {})});




 await acquired;
 await run('Textbearbeitung, Formatierungszeichen, Export',async(p)=>{
 await create(p);await ed(p).fill('Erster Absatz.');await ed(p).press('End');await ed(p).press('Enter');await p.keyboard.insertText('Zweiter Absatz.');
 await tab(p,'Start');await btn(p,'Absatzmarken und Tabulatoren').click();assert.ok(await ed(p).evaluate(x=>x.hasAttribute('data-marks')));await btn(p,'Absatzmarken und Tabulatoren').click();assert.ok(!await ed(p).evaluate(x=>x.hasAttribute('data-marks')));
 const f=await download(p,'Word-Datei (.docx)','cross.docx');const x=await xml(await zip(f),'word/document.xml');assert.match(x,/Erster Absatz/);assert.match(x,/Zweiter Absatz/);await openFile(p,f);assert.match(await ed(p).innerText(),/Zweiter Absatz/);return engine+' – beide Absätze und Absatzmarken geprüft';
 });
 await run('Offline speichern und wieder öffnen',async(p,ctx)=>{
 await create(p);await ed(p).fill('Offline-Test AlpineWriter');await p.waitForTimeout(1400);await p.getByText('Lokal gespeichert',{exact:true}).waitFor();await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForFunction(()=>!!navigator.serviceWorker.controller);
 try{serverBlocked=true;await p.reload();await p.getByRole('list').getByRole('button',{name:'Textdokument',exact:true}).first().click();assert.match(await ed(p).innerText(),/Offline-Test AlpineWriter/);await ed(p).press('End');await p.keyboard.insertText(' zweite Fassung');await p.waitForTimeout(1400);await p.reload();await p.getByRole('list').getByRole('button',{name:'Textdokument',exact:true}).first().click();assert.match(await ed(p).innerText(),/zweite Fassung/);return engine+' – Service Worker und Offline-Persistenz bei abgeschaltetem HTTP-Zugriff ('+blockedRequests+' abgefangene Anfragen)';}finally{serverBlocked=false}
 });
 await run('Responsive Menüs und Dialoge',async(p)=>{
 await create(p);for(const width of [390,768,1024,1440]){await p.setViewportSize({width,height:844});for(const name of ['Start','Einfügen','Entwurf','Layout','Referenzen','Sendungen','Überprüfen','Ansicht','Hilfe'])await tab(p,name);
 await tab(p,'Layout');await btn(p,'Papierformat').click();assert.ok(await dialog(p).evaluate(x=>{const r=x.getBoundingClientRect();return r.width<=innerWidth+1&&r.height<=innerHeight+1}));await close(p)}return engine+' – 36 Registerkarten und 4 Dialoggrößen';
 });
 await run('Tabellen bearbeiten und ODT reimportieren',async(p)=>{
 await create(p);await seed(p,'<p>AlpineOffice – Tabellenprüfung</p><table><tbody><tr><td>Alpha</td><td>Beta</td></tr><tr><td>Gamma</td><td>Delta</td></tr></tbody></table>');await select(p,'table tr:last-child td:first-child');await tab(p,'Einfügen');await btn(p,'Tabellenwerkzeuge').click();await btn(p,'Zeile darunter einfügen').click();assert.equal(await ed(p).locator('table tr').count(),3);await select(p,'table tr:last-child td:first-child');await p.keyboard.insertText('Epsilon');await tab(p,'Datei');const f=await download(p,'LibreOffice-Datei (.odt)','cross.odt');await openFile(p,f);assert.equal(await ed(p).locator('table tr').count(),3);assert.match(await ed(p).innerText(),/Epsilon/);return engine+' – Tabellenbearbeitung, ODT-Export und -Import';
 });
 const summary=report.reduce((a,x)=>(a[x.state]=(a[x.state]||0)+1,a),{});console.log('QA SUMMARY '+JSON.stringify(summary));if(summary.FAIL)process.exitCode=1;
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{await browser?.close();server.close()});
