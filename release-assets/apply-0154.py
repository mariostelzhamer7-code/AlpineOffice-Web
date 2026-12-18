from pathlib import Path
import sys,re,hashlib,json
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0153.js'));css=next(assets.glob('index-*-0153.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b)
# Uniform sizing based on window rather than individual tab contents. Small viewports retain readable controls.
start=s.index(' // Start from natural unscaled dimensions')
end=s.index('\n})}',start)
s=s[:start]+''' const scale=Math.max(.78,Math.min(1.05,available/1500,Math.max(.78,window.innerHeight/850)));
 o.style.setProperty("--alp-ribbon-scale",String(Math.floor(scale*1000)/1000));
 o.dataset.alpFit=String(Math.floor(scale*1000)/1000);o.scrollLeft=0;
'''+s[end:]
rep('Math.max(.76,Math.min(1.33,available/1220))','Math.max(.85,Math.min(1,available/1200))')
# Quick table matrix and manual dimensions in same accessible dialog.
start=s.index('function It(t,n){');end=s.index('function Lt(',start)
s=s[:start]+'''function It(t,n){
 const row=e("input",{type:"number",min:1,max:50,required:true,value:3,"aria-label":h("Zeilen")}),col=e("input",{type:"number",min:1,max:12,required:true,value:3,"aria-label":h("Spalten")});
 const label=e("div",{class:"alp-table-size","aria-live":"polite"}),grid=e("div",{class:"alp-table-grid",role:"group","aria-label":h("Tabellengröße auswählen")});
 let cells=[];
 function paint(rows,cols){label.textContent=cols+" × "+rows+" "+h("Tabelle");for(const cell of cells)cell.classList.toggle("chosen",+cell.dataset.row<=rows&&+cell.dataset.col<=cols)}
 function insert(rows,cols){if(!Number.isInteger(rows)||!Number.isInteger(cols)||rows<1||rows>50||cols<1||cols>12)return;const body=e("tbody",{},Array.from({length:rows},()=>e("tr",{},Array.from({length:cols},()=>Ft()))));t.close();n(e("table",{},body).outerHTML+"<p><br></p>")}
 for(let r=1;r<=8;r++)for(let c=1;c<=10;c++){const cell=e("button",{type:"button",class:"alp-table-cell","data-row":r,"data-col":c,"aria-label":c+" Spalten × "+r+" Zeilen",onpointerenter:()=>paint(r,c),onfocus:()=>paint(r,c),onclick:()=>insert(r,c),onkeydown:ev=>{const off={ArrowLeft:[0,-1],ArrowRight:[0,1],ArrowUp:[-1,0],ArrowDown:[1,0]}[ev.key];if(off){ev.preventDefault();const rr=Math.max(1,Math.min(8,r+off[0])),cc=Math.max(1,Math.min(10,c+off[1]));cells[(rr-1)*10+cc-1]?.focus()}}});cells.push(cell);grid.append(cell)}
 grid.addEventListener("pointerleave",()=>paint(row.valueAsNumber,col.valueAsNumber));
 for(const field of [row,col])field.addEventListener("input",()=>paint(row.valueAsNumber,col.valueAsNumber));
 paint(3,3);
 t.show(h("Tabelle einfügen"),e("div",{class:"alp-table-picker"},label,grid,e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();insert(row.valueAsNumber,col.valueAsNumber)}},e("label",{},h("Zeilen"),row),e("label",{},h("Spalten"),col),e("button",{type:"submit",class:"primary"},h("Bestätigen")))));
}'''+s[end:]
# File opening from OS launch, after initialization, import as local copy.
rep('Bn(),yr(),`serviceWorker`in navigator', '''Bn(),yr();if("launchQueue" in window){let alpLaunchChain=Promise.resolve();window.launchQueue.setConsumer(params=>{alpLaunchChain=alpLaunchChain.then(async()=>{for(const handle of params.files||[]){try{if(handle.kind==="file")await Xn(await handle.getFile())}catch(err){Z(err?.message||"Datei konnte nicht geöffnet werden.")}}})})}`serviceWorker`in navigator''')
s=s.replace('`0.1.53`','`0.1.54`').replace('"Version 0.1.53"','"Version 0.1.54"');js.write_text(s)
css.write_text(css.read_text()+'''
@media screen{
 .suite.suite-writer{height:calc(100dvh - env(safe-area-inset-top,0px) - env(safe-area-inset-bottom,0px));min-height:0;overflow:hidden}
 .suite.suite-writer>main{height:100%;min-height:0;overflow:hidden}
 .suite.suite-writer>main>.workspace{min-height:0;overflow:hidden}
 .suite.suite-writer .workspace>.work-body{flex:1 1 0;min-height:0;overflow:auto;overscroll-behavior:contain}
 .suite.suite-writer .workspace>:is(.work-title,.writer-ribbon-tabs,.toolbar,.statusbar){flex-shrink:0}
 .suite.suite-writer .workspace>.statusbar,.suite.suite-writer>main>footer{position:relative;bottom:auto;flex-shrink:0}
 .suite.suite-writer .workspace:has(.writer-toolbar[data-writer-tab="Datei"]:not([hidden]))>.writer-toolbar{flex:1;min-height:0;overflow:auto}
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]){--start-row:23px;--insert-row:23px;--ribbon-row:23px;--more-row:23px;--start-label:16px;--insert-label:16px;--ribbon-label:16px;--more-label:16px;padding:3px 4px 2px;background:var(--surface);justify-content:flex-start;align-items:stretch}
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]) .writer-group{padding:2px 6px;min-height:0;gap:2px}
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]) .writer-group-controls{gap:2px 3px}
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]) :is(.writer-tile,.start-tool,.writer-output-tile,.writer-format,.writer-command){font-family:inherit;font-size:12px;line-height:1.15;min-height:23px;padding-block:2px}
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]) :is(.writer-group-label,.writer-group-footer){font-size:11px;min-height:16px;line-height:16px}
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]) :is(.writer-tile-icon,.start-icon,.writer-output-symbol){font-size:16px;line-height:1;min-width:16px}
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]) .writer-line-icon{width:16px;height:16px}
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]) :is(.alp-large,.start-tool-main){font-size:12px;gap:3px}
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]) .alp-large .writer-tile-icon{font-size:24px}
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]) .start-tool-main .writer-line-icon{width:24px;height:24px}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Start"] .writer-group-controls select{min-height:23px;height:25px;font-size:12px}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Start"] .start-style-board :is(.start-style-gallery,.writer-heading-gallery){grid-auto-rows:23px}
 .alp-table-picker{display:grid;gap:12px;padding:4px}
 .alp-table-size{font-size:14px;font-weight:600;text-align:center;color:var(--text)}
 .alp-table-grid{display:grid;grid-template-columns:repeat(10,minmax(18px,25px));gap:4px;justify-content:center;max-width:100%}
 .alp-table-grid .alp-table-cell{box-sizing:border-box;aspect-ratio:1;width:100%;min-width:0;min-height:0;padding:0;background:var(--surface);border:1px solid var(--line);border-radius:3px}
 .alp-table-grid .alp-table-cell.chosen{background:#c9e5ff;border-color:#2077bd}
 .alp-table-grid .alp-table-cell:focus-visible{outline:2px solid #095799;outline-offset:1px}
 @media(max-width:700px){.suite.suite-writer{display:flex;flex-direction:column}.suite.suite-writer>main{flex:1;height:auto}.suite.suite-writer>.sidebar{flex-shrink:0}}
}
''')
manifest=root/'manifest.webmanifest';m=json.loads(manifest.read_text())
m['file_handlers']=[{'action':'./','accept':{'application/vnd.openxmlformats-officedocument.wordprocessingml.document':['.docx'],'application/vnd.openxmlformats-officedocument.wordprocessingml.template':['.dotx'],'application/vnd.oasis.opendocument.text':['.odt'],'text/plain':['.txt'],'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet':['.xlsx'],'application/pdf':['.pdf'],'text/csv':['.csv'],'application/x-alpineoffice':['.alpine']},'icons':[{'src':'assets/app-icon-192.png','sizes':'192x192','type':'image/png'},{'src':'assets/app-icon-512.png','sizes':'512x512','type':'image/png'}],'launch_type':'single-client'}]
manifest.write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n')
renames={p.name:p.name.replace('-0153.','-0154.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0154-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],sw.read_text()))
