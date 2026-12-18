from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0141.js'));css=next(assets.glob('index-*-0141.css'));docx=next(assets.glob('writer-docx-*-0141.js'));sw=root/'sw.js';html=root/'index.html';s=js.read_text();d=docx.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
def dr(a,b):
 global d
 assert d.count(a)==1,(a,d.count(a))
 d=d.replace(a,b)
# Only emit a Word table header flag for actual header rows: false generates a flag some importers misread.
dr('tableHeader:[...n.cells].every(cell=>cell.tagName==="TH")','tableHeader:[...n.cells].every(cell=>cell.tagName==="TH")?true:void 0')
# Signed-value charts with baseline at zero; pie charts explicitly refuse negative values rather than silently dropping them.
rep('const total=data.reduce((a,x)=>a+Math.max(0,x[1]),0);if(!total)throw Error("Kreisdiagramme benötigen positive Werte.");','const total=data.reduce((a,x)=>a+x[1],0);if(!total||data.some(x=>x[1]<0))throw Error("Kreisdiagramme benötigen nichtnegative Werte mit einer positiven Summe.");')
rep('const base=h-42,space=(w-55)/data.length;g.strokeStyle=cfg.stroke;g.beginPath();g.moveTo(40,12);g.lineTo(40,base);g.lineTo(w-10,base);g.stroke();const points=[];data.forEach(([label,v],j)=>{let x=45+j*space,y=base-(Math.max(0,v)/max)*(h-70);g.fillStyle=cfg.stroke;if(cfg.type==="bar")g.fillRect(x+space*.15,y,space*.65,base-y);points.push([x+space*.5,y]);g.fillStyle=cfg.font;g.textAlign="center";g.fillText(String(v),x+space*.5,y-6,space);g.fillText(label,x+space*.5,base+20,space-3)})','const low=Math.min(0,...data.map(x=>x[1])),high=Math.max(0,...data.map(x=>x[1])),span=high-low||1,top=24,bottom=h-42,yAt=v=>top+(high-v)/span*(bottom-top),base=yAt(0),space=(w-55)/data.length;g.strokeStyle=cfg.stroke;g.beginPath();g.moveTo(40,12);g.lineTo(40,bottom);g.moveTo(40,base);g.lineTo(w-10,base);g.stroke();const points=[];data.forEach(([label,v],j)=>{let x=45+j*space,y=yAt(v);g.fillStyle=cfg.stroke;if(cfg.type==="bar")g.fillRect(x+space*.15,Math.min(y,base),space*.65,Math.abs(base-y));points.push([x+space*.5,y]);g.fillStyle=cfg.font;g.textAlign="center";g.fillText(String(v),x+space*.5,v<0?Math.min(h-22,y+14):Math.max(12,y-6),space);g.fillText(label,x+space*.5,h-8,space-3)})')
# Carry Alpine graphic data alongside an accessible Word image name. Word still shows the picture, Alpine can re-edit on reimport.
dr('const styles=[];for(const entry of docs){const tpl=document.createElement("template");tpl.innerHTML=entry.html;for(const image of tpl.content.querySelectorAll("img"))styles.push(image.dataset.alpImageStyle||"")}','const styles=[],metadata=[];for(const entry of docs){const tpl=document.createElement("template");tpl.innerHTML=entry.html;for(const image of tpl.content.querySelectorAll("img")){styles.push(image.dataset.alpImageStyle||"");metadata.push((image.dataset.alpShape||"").slice(0,4000))}}')
dr('if(!styles.some(Boolean))return blob;const zip=','if(!styles.some(Boolean)&&!metadata.some(Boolean))return blob;const zip=')
dr('const style=styles[index],sp=pic.getElementsByTagNameNS(picNS,"spPr")[0];if(!sp||!style)return;', '''const style=styles[index],sp=pic.getElementsByTagNameNS(picNS,"spPr")[0];if(metadata[index]){let ancestor=pic;while(ancestor&&!["inline","anchor"].includes(ancestor.localName))ancestor=ancestor.parentElement;const prop=ancestor?.getElementsByTagNameNS("http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing","docPr")[0];if(prop)prop.setAttribute("name","AlpineGraphic:"+metadata[index])}if(!sp||!style)return;''')
dr('if(docPr?.getAttribute("descr"))img.alt=docPr.getAttribute("descr");', '''if(docPr?.getAttribute("descr"))img.alt=docPr.getAttribute("descr");const name=docPr?.getAttribute("name")||"";if(name.startsWith("AlpineGraphic:")&&name.length<=4014)try{const cfg=JSON.parse(name.slice(14));if(["shape","textbox","chart"].includes(cfg.kind)&&["rectangle","rounded","ellipse","arrow","triangle","textbox","bar","line","pie"].includes(cfg.type)&&typeof cfg.text==="string"&&cfg.text.length<=3000&&[cfg.fill,cfg.stroke,cfg.font].every(v=>/^#[0-9a-f]{6}$/i.test(v))&&[cfg.width,cfg.height].every(v=>Number.isFinite(v)&&v>=1&&v<=24))img.dataset.alpShape=JSON.stringify(cfg)}catch{}''')
# Correct off-by-one of marker: "AlpineGraphic:" = 14 chars.
s=s.replace('`0.1.41`','`0.1.42`').replace('"Version 0.1.41"','"Version 0.1.42"');js.write_text(s);docx.write_text(d)
renames={p.name:p.name.replace('-0141.','-0142.') for p in (js,css,docx)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,docx):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0142-"+hashlib.sha256((s+d).encode()).hexdigest()[:10]+m[2],sw.read_text()))
