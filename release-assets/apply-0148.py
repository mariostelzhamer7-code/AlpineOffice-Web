from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0147.js'));css=next(assets.glob('index-*-0147.css'));docx=next(assets.glob('writer-docx-*-0147.js'));sw=root/'sw.js';html=root/'index.html';s=js.read_text();d=docx.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
def dr(a,b):
 global d
 assert d.count(a)==1,(a,d.count(a))
 d=d.replace(a,b)
# Status bar zoom, synchronized with View ribbon and persisted per document.
start=s.index('function alpZoom(){');end=s.index('function alpSetWidth',start)
s=s[:start]+'''let alpZoomSlider,alpZoomLabel;
function alpSetZoom(value,save=true){const percent=Math.max(25,Math.min(200,Math.round(Number(value)||100)));M.alpZoom=percent/100;_e.style.setProperty("--alp-zoom",M.alpZoom);if(alpZoomSlider)alpZoomSlider.value=String(percent);if(alpZoomLabel)alpZoomLabel.textContent=percent+" %";alpScheduleFlow();if(save)r.change()}
function alpZoom(){const input=e("input",{type:"number",min:25,max:200,step:5,value:Math.round((M.alpZoom||1)*100),"aria-label":"Zoom in Prozent"});r.show("Zoom",e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();alpSetZoom(input.value);r.close()}},e("label",{},"Zoom (%)",input),e("div",{class:"alp-zoom-presets"},...[50,75,100,125,150,200].map(value=>e("button",{type:"button",onclick:()=>{alpSetZoom(value);r.close()}},value+" %"))),e("button",{type:"submit",class:"primary"},"Anwenden")))}
function alpZoomControls(){const button=(name,label,fn)=>e("button",{type:"button",title:name,"aria-label":name,onclick:fn},label);alpZoomSlider=e("input",{type:"range",min:25,max:200,step:5,value:Math.round((M.alpZoom||1)*100),"aria-label":"Dokumentzoom",oninput:ev=>alpSetZoom(ev.target.value,false),onchange:ev=>alpSetZoom(ev.target.value)});alpZoomLabel=button("Zoom einstellen",Math.round((M.alpZoom||1)*100)+" %",alpZoom);alpZoomLabel.className="alp-zoom-percent";return e("div",{class:"alp-status-zoom","aria-label":"Zoomsteuerung"},button("Lupe – Zoomeinstellungen","⌕",alpZoom),button("Verkleinern","−",()=>alpSetZoom(Math.round((M.alpZoom||1)*100)-10)),alpZoomSlider,button("Vergrößern","+",()=>alpSetZoom(Math.round((M.alpZoom||1)*100)+10)),alpZoomLabel)}
''' +s[end:]
# Declare vars before calls; initial setup only applies zoom style, no reliance on DOM.
rep('if([.5,.75,1,1.25,1.5].includes(M.alpZoom))_e.style.setProperty("--alp-zoom",M.alpZoom);','if(Number.isFinite(M.alpZoom)&&M.alpZoom>=.25&&M.alpZoom<=2)_e.style.setProperty("--alp-zoom",M.alpZoom);')
rep('alpButton("100 %","100",()=>{M.alpZoom=1;_e.style.setProperty("--alp-zoom",1);r.change()})','alpButton("100 %","100",()=>alpSetZoom(100))')
rep('output:Ut,status:o,beforePrint','output:Ut,status:o,zoomControls:alpZoomControls(),beforePrint')
rep('En.has(n.id)?h(`Speichern ausstehend`):h(`Lokal gespeichert`))))','En.has(n.id)?h(`Speichern ausstehend`):h(`Lokal gespeichert`)),d.zoomControls||null))')
# New SmartArt layouts matching native group geometry.
rep('["hierarchy","Organigramm"],["list","Liste"]','["hierarchy","Organigramm"],["list","Liste"],["matrix","Matrix / Raster"],["comparison","Vergleich in zwei Spalten"]')
rep('}else{const step=h/count;data.forEach((v,j)=>box(w/2,step*(j+.5),w*.88,step*.78,v,j))}}','''}else if(cfg.type==="matrix"||cfg.type==="comparison"){const cols=2,rows=Math.ceil(count/cols),bw=w/cols*.85,bh=h/rows*.8;data.forEach((v,j)=>{const column=cfg.type==="comparison"?Math.floor(j/rows):j%cols,row=cfg.type==="comparison"?j%rows:Math.floor(j/cols);box(w/cols*(column+.5),h/rows*(row+.5),bw,bh,v,j)})}else{const step=h/count;data.forEach((v,j)=>box(w/2,step*(j+.5),w*.88,step*.78,v,j))}}''')
# Reuse actual renderer for live preview, so preview and export match.
p0=s.index('function alpGraphic(kind,existing)');p1=s.index('function alpEditGraphic()',p0)
block=s[p0:p1]
a=block.index('const cfg={kind,type:type.value');b=block.index(' const img=existing',a)
render=block[a:b];cfg,draw=render.split('const c=e("canvas");',1)
block=block[:a]+'const cfg=config(),c=render(cfg);'+block[b:]
insert=block.index(' r.show(kind===')
helper=''' const config=()=>{'''+cfg.replace('const cfg=','return ',1)+'''};
function render(cfg){if(![cfg.width,cfg.height].every(v=>Number.isFinite(v)&&v>=1&&v<=24))throw Error("Breite und Höhe müssen zwischen 1 und 24 cm liegen.");const c=e("canvas");'''+draw+'''return c}
const preview=e("div",{class:"alp-graphic-preview","aria-label":"Grafikvorschau"});function refresh(){try{const canvas=render(config());canvas.setAttribute("aria-label","Vorschau der Grafik");preview.replaceChildren(canvas)}catch(error){preview.replaceChildren(e("small",{},error.message))}}for(const field of [type,text,fill,stroke,font,width,height])field.addEventListener("input",refresh);refresh();
'''
block=block[:insert]+helper+block[insert:]
block=block.replace('e("label",{},"Typ",type),e("label",{},kind===','e("label",{},"Typ",type),preview,e("label",{},kind===')
s=s[:p0]+block+s[p1:]
d=d.replace('"process","cycle","hierarchy","list"].includes(cfg.type)','"process","cycle","hierarchy","list","matrix","comparison"].includes(cfg.type)')
dr('}else{const step=h/n;data.forEach((v,j)=>nodes.push(alpNativeShape(cfg,w*.06,j*step+step*.1,w*.88,step*.8,"rounded",v)))}return', '''}else if(cfg.type==="matrix"||cfg.type==="comparison"){const rows=Math.ceil(n/2),cw=w/2,ch=h/rows;data.forEach((v,j)=>{const col=cfg.type==="comparison"?Math.floor(j/rows):j%2,row=cfg.type==="comparison"?j%rows:Math.floor(j/2);nodes.push(alpNativeShape(cfg,cw*(col+.075),ch*(row+.1),cw*.85,ch*.8,"rounded",v))})}else{const step=h/n;data.forEach((v,j)=>nodes.push(alpNativeShape(cfg,w*.06,j*step+step*.1,w*.88,step*.8,"rounded",v)))}return''')
# Local grammar: targeted conjugation and standard spelling; allow ignoring individual findings.
rep('function alpCheckText(){\n const known=', 'function alpCheckText(){\n const ignored=new Set;const known=')
rep('wiederrum:"wiederum"}','wiederrum:"wiederum",desweiteren:"des Weiteren",imvorhinein:"im Vorhinein",wiederspiegeln:"widerspiegeln",orginal:"Original",professionel:"professionell",selbständig:"selbständig",expresso:"Espresso",vorraussetzung:"Voraussetzung",korregieren:"korrigieren",reihenfole:"Reihenfolge"}')
rep('for(const match of run.text.matchAll(/\\baufjedenfall\\b/giu))push(run,match.index,match.index+match[0].length,"auf jeden Fall","Getrennt- und Großschreibung")','''for(const match of run.text.matchAll(/\\baufjedenfall\\b/giu))push(run,match.index,match.index+match[0].length,"auf jeden Fall","Getrennt- und Großschreibung");for(const [forms,expected] of [[["werde","wirst","wird","werden","werdet"],{ich:"werde",du:"wirst",er:"wird",es:"wird",wir:"werden",ihr:"werdet"}],[["kann","kannst","können","könnt"],{ich:"kann",du:"kannst",er:"kann",es:"kann",wir:"können",ihr:"könnt"}],[["muss","musst","müssen","müsst"],{ich:"muss",du:"musst",er:"muss",es:"muss",wir:"müssen",ihr:"müsst"}]]){for(const match of run.text.matchAll(new RegExp("\\\\b(ich|du|er|es|wir|ihr)\\\\s+("+forms.join("|")+")\\\\b","giu"))){const wanted=expected[match[1].toLowerCase()];if(wanted&&match[2].toLowerCase()!==wanted)push(run,match.index,match.index+match[0].length,match[1]+" "+wanted,"Mögliche falsche Verbform")}}for(const match of run.text.matchAll(/\\b(?:im allgemeinen|im großen und ganzen|des weiteren|im voraus)\\b/giu)){const replacements={"im allgemeinen":"im Allgemeinen","im großen und ganzen":"im Großen und Ganzen","des weiteren":"des Weiteren","im voraus":"im Voraus"},wanted=replacements[match[0].toLowerCase()],fixed=/^[A-Z]/.test(match[0])?wanted[0].toUpperCase()+wanted.slice(1):wanted;if(fixed!==match[0])push(run,match.index,match.index+match[0].length,fixed,"Großschreibung fester Wendungen")}''')
rep('return result.slice(0,200);','return result.filter(issue=>!ignored.has(issue.label+"|"+issue.original)).slice(0,200);')
rep('}, "Korrigieren"','}, "Korrigieren"') if False else None
rep('},"Korrigieren")))))}','},"Korrigieren"),e("button",{type:"button",onclick:()=>{ignored.add(issue.label+"|"+issue.original);show()}},"Ignorieren")))))}')
# More local macro steps, safety checks, saved macros can be edited.
rep('["hyphen","Automatische Silbentrennung einschalten"]],saved=', '["hyphen","Automatische Silbentrennung einschalten"],["trim","Leerzeichen am Absatzende entfernen"],["nbsp","Geschützte Leerzeichen bei Maßeinheiten"],["punctuation","Leerzeichen vor Satzzeichen bereinigen"]],saved=')
rep('else if(key==="empty"){let previous=false;', '''else if(["trim","nbsp","punctuation"].includes(key)){const walk=document.createTreeWalker(i,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest("[contenteditable=false],pre,code,a")?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});while(walk.nextNode()){const node=walk.currentNode;let next=node.data;if(key==="trim"&&!node.nextSibling&&/^(P|DIV|H[1-6]|LI|TD|TH)$/.test(node.parentElement.tagName))next=next.replace(/[ \\t]+$/g,"");else if(key==="nbsp")next=next.replace(/(\\d) (cm|mm|km|kg|mg|ml|°C|%|€)(?![\\p{L}])/gu,"$1\\u00a0$2");else if(key==="punctuation")next=next.replace(/[ \\t]+([,;!?])/g,"$1");if(next!==node.data){node.data=next;changes++}}}else if(key==="empty"){let previous=false;''')
rep('checked:true})}));function run(keys)', 'checked:!["trim","nbsp","punctuation"].includes(key)})}));function run(keys)')
rep('e("strong",{},entry.name),e("button",{type:"button",onclick:()=>{r.close();run(entry.keys.filter(key=>actions.some(a=>a[0]===key)))}},"Ausführen"),','e("strong",{},entry.name),e("button",{type:"button",onclick:()=>{name.value=entry.name;for(const c of checks)c.input.checked=entry.keys.includes(c.key);name.focus()}},"Bearbeiten"),e("button",{type:"button",onclick:()=>{r.close();run(entry.keys.filter(key=>actions.some(a=>a[0]===key)))}},"Ausführen"),')
# Selectively accept/reject simple paragraph changes; do not guess alignment of inserted/deleted paragraphs.
rep('function alpChangeMarks(){','''function alpReviewParagraphs(){const old=M.review?.original;if(!old){r.notice("Aktiviere zuerst Änderungen erfassen.");return}const base=e("div"),current=e("div");base.innerHTML=G(old.html||"");current.innerHTML=G(i.innerHTML);const simple=node=>node.nodeType===3?!node.textContent.trim():node.nodeType===1&&/^(P|H[1-6]|DIV)$/.test(node.tagName)&&!node.querySelector("p,div,h1,h2,h3,h4,h5,h6,table,img,hr,[contenteditable=false],video");const clean=root=>[...root.children];const a=clean(base),b=clean(current),live=clean(i);if(![base,current,i].every(root=>[...root.childNodes].every(simple))||a.length!==b.length||b.length!==live.length){r.notice("Einzelprüfung unterstützt derzeit gleich viele einfache Textabsätze. Für strukturelle Änderungen den Fassungsvergleich verwenden.");return}const changed=a.map((node,k)=>node.outerHTML!==b[k].outerHTML?k:-1).filter(k=>k>=0);function choose(k,accept){if(accept){a[k].replaceWith(b[k].cloneNode(true));old.html=base.innerHTML;r.change()}else{live[k].replaceWith(a[k].cloneNode(true));i.dispatchEvent(new Event("input"))}alpReviewParagraphs()}r.show("Absatzänderungen einzeln prüfen",e("div",{class:"alp-feature-list"},e("p",{},changed.length?changed.length+" offene Absatzänderungen":"Keine offenen Absatzänderungen."),...changed.map(k=>e("div",{class:"alp-review-entry"},e("strong",{},"Absatz "+(k+1)),e("div",{class:"alp-review-before"},e("small",{},"Vorher"),e("p",{},a[k].textContent||"(leer)")),e("div",{class:"alp-review-after"},e("small",{},"Nachher"),e("p",{},b[k].textContent||"(leer)")),e("div",{class:"alp-review-actions"},e("button",{type:"button",onclick:()=>choose(k,true)},"Annehmen"),e("button",{type:"button",onclick:()=>choose(k,false)},"Ablehnen")))),e("button",{type:"button",onclick:()=>{r.close();alpChangeMarks()}},"Gesamtvergleich")))}
function alpChangeMarks(){''')
rep('out,e("button",{type:"button",onclick:()=>{r.close();He.click()}},"Fassungen vergleichen / annehmen oder verwerfen")','out,e("button",{type:"button",onclick:()=>alpReviewParagraphs()},"Absätze einzeln prüfen"),e("button",{type:"button",onclick:()=>{r.close();He.click()}},"Fassungen vergleichen / annehmen oder verwerfen")')
s=s.replace('`0.1.47`','`0.1.48`').replace('"Version 0.1.47"','"Version 0.1.48"');js.write_text(s);docx.write_text(d)
css.write_text(css.read_text()+'''
.statusbar .alp-status-zoom{margin-left:auto;display:flex;align-items:center;gap:4px;flex-shrink:0;min-height:26px}
.alp-status-zoom button{border:0;background:transparent;color:inherit;padding:2px 6px;min-width:24px;min-height:26px;font-size:15px;line-height:1;border-radius:4px;cursor:pointer}
.alp-status-zoom button:hover{background:#dce7f1;color:#154578}
.alp-status-zoom input[type=range]{width:clamp(72px,12vw,150px);margin:0 2px;padding:0;accent-color:#2467a8;cursor:pointer}
.alp-status-zoom .alp-zoom-percent{font-size:12px;min-width:48px;text-align:right;font-variant-numeric:tabular-nums}
.alp-zoom-presets{display:flex;flex-wrap:wrap;gap:7px}.alp-graphic-preview{background:#f4f6f8;border:1px solid #d5dce3;padding:10px;border-radius:6px;min-height:80px;text-align:center}.alp-graphic-preview canvas{max-width:100%;max-height:210px;width:auto;height:auto;object-fit:contain}
.alp-review-entry{border:1px solid var(--line);border-radius:7px;padding:10px;display:grid;gap:8px}.alp-review-entry p{margin:4px 0;white-space:pre-wrap;overflow-wrap:anywhere}.alp-review-before{background:#fde8e8;color:#8f2424;padding:8px;border-radius:4px}.alp-review-after{background:#e5f4e9;color:#226237;padding:8px;border-radius:4px}.alp-review-actions{display:flex;gap:10px}
@media print{.alp-status-zoom{display:none!important}}
''')
renames={p.name:p.name.replace('-0147.','-0148.') for p in (js,css,docx)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,docx):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0148-"+hashlib.sha256((s+d).encode()).hexdigest()[:10]+m[2],sw.read_text()))
