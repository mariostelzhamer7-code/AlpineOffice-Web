from pathlib import Path
import sys,re,hashlib,json
root=Path(sys.argv[1]);assets=root/'assets';js,=assets.glob('index-*-0135.js');css,=assets.glob('index-*-0135.css');docx,=assets.glob('writer-docx-*.js');sw=root/'sw.js';html=root/'index.html';s=js.read_text();d=docx.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
def dr(a,b):
 global d
 assert d.count(a)==1,(a,d.count(a));d=d.replace(a,b)
# Image formatting modal: measured dimensions, proportional sizing, wrap and optional anchor offsets.
a=s.index('function kt(t,n,r){');b=s.index('var At=',a)
s=s[:a]+'''function alpImageOffset(value){return /^-?\\d+(?:\\.\\d+)?cm$/.test(value)&&Math.abs(parseFloat(value))<=30}
function alpImageWrap(image,mode){image.style.cssFloat=["left","right"].includes(mode)?mode:"";if(["behind","front"].includes(mode)){image.dataset.alpWrap=mode;if(!alpImageOffset(image.style.left))image.style.left="0cm";if(!alpImageOffset(image.style.top))image.style.top="0cm"}else{delete image.dataset.alpWrap;image.style.removeProperty("left");image.style.removeProperty("top")}}
function kt(t,n,r){
 if(!n?.isConnected){t.notice("Wähle zuerst ein Bild im Dokument oder über Bilder auswählen.");return}
 const cm=96/2.54,round=x=>Math.round(x*100)/100,clamp=x=>Math.max(.1,Math.min(25,x));
 const initialW=clamp(parseFloat(n.style.width)||n.offsetWidth/cm||n.naturalWidth/cm||5),initialH=clamp(parseFloat(n.style.height)||n.offsetHeight/cm||n.naturalHeight/cm||5),ratio=initialW/initialH||1;
 const field=(label,value,min=.1,max=25)=>e("input",{type:"number",min,max,step:"any",required:true,value:round(value),"aria-label":label});
 const width=field("Bildbreite (cm)",initialW),height=field("Bildhöhe (cm)",initialH),lock=e("input",{type:"checkbox",checked:true,"aria-label":"Seitenverhältnis beibehalten"});
 const wrap=e("select",{"aria-label":"Textumfluss"},[["","Mit Text in Zeile"],["left","Links mit Textumfluss"],["right","Rechts mit Textumfluss"],["behind","Hinter den Text"],["front","Vor den Text"]].map(([value,label])=>e("option",{value},label)));
 wrap.value=n.dataset.alpWrap||n.style.cssFloat||"";
 const x=field("Horizontaler Abstand (cm)",parseFloat(n.style.left)||0,-30,30),y=field("Vertikaler Abstand (cm)",parseFloat(n.style.top)||0,-30,30),label=(t,n)=>e("label",{},t,n),position=e("div",{class:"alp-image-position-fields"},label("Horizontaler Abstand zum Absatz (cm)",x),label("Vertikaler Abstand zum Absatz (cm)",y));
 const toggle=()=>{position.hidden=!["behind","front"].includes(wrap.value)};wrap.addEventListener("change",toggle);toggle();
 width.addEventListener("input",()=>{if(lock.checked&&width.valueAsNumber>0)height.value=round(clamp(width.valueAsNumber/ratio))});
 height.addEventListener("input",()=>{if(lock.checked&&height.valueAsNumber>0)width.value=round(clamp(height.valueAsNumber*ratio))});
 t.show("Bild formatieren",e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();n.style.width=width.valueAsNumber+"cm";n.style.height=height.valueAsNumber+"cm";alpImageWrap(n,wrap.value);if(n.dataset.alpWrap){n.style.left=x.valueAsNumber+"cm";n.style.top=y.valueAsNumber+"cm"}r();t.close()}},label("Bildbreite (cm)",width),label("Bildhöhe (cm)",height),e("label",{class:"alp-check-row"},lock,"Seitenverhältnis beibehalten"),label("Textumfluss",wrap),position,e("button",{type:"submit",class:"primary"},"Bestätigen")));
}
'''+s[b:]
# Keep metadata and anchor offsets in document sanitizer.
rep('const imageStyle=e.tagName==="IMG"&&','const imageWrap=e.tagName==="IMG"&&["behind","front"].includes(e.dataset.alpWrap)?e.dataset.alpWrap:"",imageX=e.style.left,imageY=e.style.top;\nconst imageStyle=e.tagName==="IMG"&&')
rep('if(imageStyle)e.dataset.alpImageStyle=imageStyle;let[i,a,o]=n;','if(imageStyle)e.dataset.alpImageStyle=imageStyle;if(imageWrap){e.dataset.alpWrap=imageWrap;e.style.left=alpImageOffset(imageX)?imageX:"0cm";e.style.top=alpImageOffset(imageY)?imageY:"0cm"}let[i,a,o]=n;')
# Select every image, including images behind text, using a chooser. Selection overlay lives outside contenteditable.
rep('i.addEventListener(`click`,e=>{s=e.target.closest(`img`)});','i.addEventListener(`click`,e=>{s=e.target.closest(`img`);alpUpdateImageBox()});')
rep('he();const alpPageLayers=', '''he();
 const alpImageBox=e("div",{class:"alp-image-selection",hidden:true,"aria-label":"Bildauswahl"}),alpImageSize=e("button",{type:"button",class:"alp-image-handle","aria-label":"Bildgröße ändern",title:"Zum Ändern der Größe ziehen"}),alpImageDrag=e("button",{type:"button",class:"alp-image-move","aria-label":"Bildposition ändern",title:"Bild verschieben"},"↕");
 alpImageBox.append(alpImageSize,alpImageDrag);alpPage.append(alpImageBox);
 function alpUpdateImageBox(){
  if(!s?.isConnected||!i.contains(s)){alpImageBox.hidden=true;return}
  const a=alpPage.getBoundingClientRect(),b=s.getBoundingClientRect(),scale=a.width/alpPage.offsetWidth||1;if(!b.width||!b.height){alpImageBox.hidden=true;return}
  alpImageBox.hidden=false;alpImageBox.style.left=(b.left-a.left)/scale+"px";alpImageBox.style.top=(b.top-a.top)/scale+"px";alpImageBox.style.width=b.width/scale+"px";alpImageBox.style.height=b.height/scale+"px";alpImageDrag.hidden=!s.dataset.alpWrap;
 }
 function alpSelectImage(){const images=[...i.querySelectorAll("img")];if(!images.length){r.notice("Dieses Dokument enthält noch kein Bild.");return}
  alpChoice("Bilder auswählen",images.map((image,index)=>[index,(image.alt||"Bild "+(index+1))+(image.dataset.alpWrap==="behind"?" · Hinter dem Text":image.dataset.alpWrap==="front"?" · Vor dem Text":"")]),index=>{s=images[index];s.scrollIntoView({block:"center",inline:"nearest"});alpUpdateImageBox()})
 }
 function alpImageWrapMenu(){if(!s?.isConnected){alpSelectImage();return}const image=s;alpChoice("Textumfluss",[["","Mit Text in Zeile"],["left","Links mit Textumfluss"],["right","Rechts mit Textumfluss"],["behind","Hinter den Text"],["front","Vor den Text"]],mode=>{alpImageWrap(image,mode);i.dispatchEvent(new Event("input"));alpUpdateImageBox()})}
 function alpImagePointer(handle,move){
  let drag=null;const cm=96/2.54,clamp=x=>Math.max(.1,Math.min(25,x)),offset=x=>Math.max(-30,Math.min(30,x)),round=x=>Math.round(x*1000)/1000;
  handle.addEventListener("pointerdown",ev=>{if(!s?.isConnected)return;ev.preventDefault();ev.stopPropagation();const image=s,a=alpPage.getBoundingClientRect(),b=image.getBoundingClientRect(),scale=a.width/alpPage.offsetWidth||1;drag={image,scale,x:ev.clientX,y:ev.clientY,w:b.width/scale/cm,h:b.height/scale/cm,left:parseFloat(image.style.left)||0,top:parseFloat(image.style.top)||0,original:[image.style.width,image.style.height,image.style.left,image.style.top]};handle.setPointerCapture(ev.pointerId)});
  handle.addEventListener("pointermove",ev=>{if(!drag)return;const {image,scale,x,y,w,h,left,top}=drag,dx=(ev.clientX-x)/scale/cm,dy=(ev.clientY-y)/scale/cm;if(move){image.style.left=round(offset(left+dx))+"cm";image.style.top=round(offset(top+dy))+"cm"}else{const factor=Math.max(.1,Math.min(25/w,25/h,1+(Math.abs(dx/w)>Math.abs(dy/h)?dx/w:dy/h)));image.style.width=round(clamp(w*factor))+"cm";image.style.height=round(clamp(h*factor))+"cm"}alpUpdateImageBox()});
  handle.addEventListener("pointerup",()=>{if(!drag)return;drag=null;i.dispatchEvent(new Event("input"));alpUpdateImageBox()});
  handle.addEventListener("pointercancel",()=>{if(!drag)return;const {image,original}=drag;[image.style.width,image.style.height,image.style.left,image.style.top]=original;drag=null;alpUpdateImageBox()});
  handle.addEventListener("keydown",ev=>{if(!s?.isConnected||!["ArrowLeft","ArrowRight","ArrowUp","ArrowDown"].includes(ev.key))return;ev.preventDefault();const delta=["ArrowRight","ArrowDown"].includes(ev.key)?.2:-.2;if(move){const key=["ArrowLeft","ArrowRight"].includes(ev.key)?"left":"top";s.style[key]=round(offset((parseFloat(s.style[key])||0)+delta))+"cm"}else{const w=s.offsetWidth/cm,h=s.offsetHeight/cm;s.style.width=round(clamp(w+delta))+"cm";s.style.height=round(clamp(h*(w+delta)/w))+"cm"}i.dispatchEvent(new Event("input"));alpUpdateImageBox()})
 }
 alpImagePointer(alpImageSize,false);alpImagePointer(alpImageDrag,true);i.addEventListener("keydown",ev=>{if(ev.key==="Escape"){s=null;alpUpdateImageBox()}});i.addEventListener("input",()=>requestAnimationFrame(alpUpdateImageBox));i.addEventListener("load",()=>requestAnimationFrame(alpUpdateImageBox),true);
 const alpPageLayers=''')
rep('if(result)o.textContent=a()+" · "+result.count+(result.count===1?" Seite":" Seiten")','if(result)o.textContent=a()+" · "+result.count+(result.count===1?" Seite":" Seiten");alpUpdateImageBox()')
rep('alpButton("Bild verschieben","↕",alpMoveImage),alpButton("Bildformatvorlagen","▧",alpImageStyles)','alpButton("Bild verschieben","↕",alpMoveImage),alpButton("Bildformatvorlagen","▧",alpImageStyles),alpButton("Textumfluss","▤",alpImageWrapMenu),alpButton("Bilder auswählen","▣",alpSelectImage)')
# Overlay / front ordering for PDF. Keep underlying image before text and foreground image after text.
a=s.index(' for(const {node,b} of pictures){');b=s.index('\n for(const run of runs)',a)
old=s[a:b];draw=old.replace(' for(const {node,b} of pictures){',' const drawPictures=front=>{for(const {node,b} of pictures){if((node.dataset.alpWrap==="front")!==front)continue;')+'};drawPictures(false);'
s=s[:a]+draw+s[b:]
rep(' ctx.restore();ctx.font="12px Arial";',' drawPictures(true);ctx.restore();ctx.font="12px Arial";')
# DOCX import/export for floating front/behind anchors with wrapping disabled and offsets.
dr('floating:[`left`,`right`].includes(u)?','floating:["behind","front"].includes(e.dataset.alpWrap)?{behindDocument:e.dataset.alpWrap==="behind",allowOverlap:true,horizontalPosition:{relative:Mn.COLUMN,offset:Math.round((parseFloat(e.style.left)||0)*360000)},verticalPosition:{relative:Nn.PARAGRAPH,offset:Math.round((parseFloat(e.style.top)||0)*360000)},wrap:{type:Pr.NONE}}:[`left`,`right`].includes(u)?')
dr('const docPr=source.getElementsByTagNameNS(wpNS,"docPr")[0];','''const anchor=source.getElementsByTagNameNS(wpNS,"anchor")[0];if(anchor&&anchor.getElementsByTagNameNS(wpNS,"wrapNone").length){img.dataset.alpWrap=anchor.getAttribute("behindDoc")==="1"?"behind":"front";const offset=tag=>{const el=anchor.getElementsByTagNameNS(wpNS,tag)[0],v=Number(el?.getElementsByTagNameNS(wpNS,"posOffset")[0]?.textContent)/360000;return Number.isFinite(v)?Math.max(-30,Math.min(30,v)).toFixed(3)+"cm":"0cm"};img.style.left=offset("positionH");img.style.top=offset("positionV")}
  const docPr=source.getElementsByTagNameNS(wpNS,"docPr")[0];''')
s=s.replace('`0.1.35`','`0.1.36`').replace('"Version 0.1.35"','"Version 0.1.36"');js.write_text(s);docx.write_text(d)
css.write_text(css.read_text()+'''\n.paper:has(img[data-alp-wrap]){position:relative;isolation:isolate}
.paper :has(>img[data-alp-wrap]){position:relative}
.paper img[data-alp-wrap]{position:absolute;float:none!important;display:block;max-width:none;max-height:none}
.paper img[data-alp-wrap="behind"]{z-index:-1;pointer-events:none}
.paper img[data-alp-wrap="front"]{z-index:3}
.alp-image-selection{position:absolute;border:1.5px solid #1976d4;z-index:5;pointer-events:none;box-sizing:border-box}
.alp-image-selection[hidden],.alp-image-move[hidden],.alp-image-position-fields[hidden]{display:none!important}
.alp-image-handle,.alp-image-move{pointer-events:auto;position:absolute;touch-action:none;border:1.5px solid #1976d4;background:white;border-radius:4px;padding:0;color:#1976d4;box-shadow:0 1px 5px #0003}
.alp-image-handle{width:20px;height:20px;right:-10px;bottom:-10px;cursor:nwse-resize}
.alp-image-move{width:28px;height:28px;left:calc(50% - 14px);top:-31px;cursor:move;font-size:18px}
.alp-image-position-fields{display:grid;gap:8px}
@media print{.alp-image-selection{display:none!important}}
''')
renames={p.name:p.name.replace('-0135.','-0136.') if '-0135.' in p.name else p.name.replace('-0134.','-0136.') for p in (js,css,docx)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,docx):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0136-"+hashlib.sha256((s+d).encode()).hexdigest()[:10]+m[2],sw.read_text()))
assert all((root/p).is_file() for p in json.loads(re.search(r"const files = (\[.*?\]);",sw.read_text()).group(1)))
