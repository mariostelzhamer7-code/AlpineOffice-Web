from pathlib import Path
import sys,re,json,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js,=assets.glob('index-*-0131.js');css,=assets.glob('index-*-0131.css');docx,=assets.glob('writer-docx-*.js');merge,=assets.glob('writer-merge-*.js');html=root/'index.html';sw=root/'sw.js'
s=js.read_text();d=docx.read_text();m=merge.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
def dr(a,b):
 global d
 assert d.count(a)==1,(a,d.count(a));d=d.replace(a,b)
def mr(a,b):
 global m
 assert m.count(a)==1,(a,m.count(a));m=m.replace(a,b)
# Screen-only pagination. No document text, selection, or saved structure is changed.
rep('function alpLayoutPaper(paper,data){','''function alpPageFlow(paper,data,layer){
 if(!paper.isConnected||!paper.clientWidth)return null;
 const [w,h]=alpPaperDims(data),width=paper.clientWidth,height=width*h/w,gap=24,step=height+gap;
 const style=getComputedStyle(paper),top=parseFloat(style.paddingTop)||0,bottom=parseFloat(style.paddingBottom)||0;
 const scale=paper.getBoundingClientRect().width/paper.offsetWidth||1,rect=()=>paper.getBoundingClientRect();
 const position=node=>{let b=node.getBoundingClientRect(),a=rect();return {top:(b.top-a.top)/scale,bottom:(b.bottom-a.top)/scale,height:b.height/scale}};
 paper.style.removeProperty("--alp-flow-min-height");
 for(const node of paper.querySelectorAll("[data-alp-flow-shift]")){node.removeAttribute("data-alp-flow-shift");node.style.removeProperty("--alp-flow-shift");node.style.removeProperty("--alp-flow-base")}
 let page=0,large=false,max=top,force=false;const skips=new Set();
 const blocks=[...paper.children].filter(node=>!node.matches("[data-alp-note-list]")||node.textContent.trim());
 for(const node of blocks){
  if(node.hasAttribute("data-page-break")){force=true;continue}
  let box=position(node);if(!box.height&&!node.textContent.trim())continue;
  const usable=Math.max(40,height-top-bottom),isLarge=box.height>usable;
  if(force||box.top>page*step+height-bottom||(!isLarge&&box.bottom>page*step+height-bottom&&box.top>page*step+top+1)){
   const next=force?page+1:Math.max(page+1,Math.floor(box.top/step));
   const target=next*step+top,delta=Math.max(0,target-box.top);
   if(delta>0){const base=parseFloat(getComputedStyle(node).marginTop)||0;node.dataset.alpFlowShift="";node.style.setProperty("--alp-flow-base",base+"px");node.style.setProperty("--alp-flow-shift",delta+"px");box=position(node)}
   page=next;force=false;
  }
  if(isLarge||box.bottom>page*step+height-bottom){large=true;while(box.bottom>(page+1)*step+top){skips.add(page);page++}}
  max=Math.max(max,box.bottom);
 }
 if(force)page++;
 const textExtent=paper.scrollHeight-bottom;
 if(!blocks.length||[...paper.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())){max=Math.max(max,textExtent);for(let n=0;(n+1)*step<max;n++)skips.add(n)}
 page=Math.max(page,Math.max(0,Math.ceil((max+bottom+gap)/step)-1));
 const count=Math.max(1,page+1);paper.style.setProperty("--alp-flow-min-height",(count*step-gap)+"px");
 if(layer){layer.replaceChildren(...Array.from({length:Math.min(count,500)},(_,n)=>{const page=document.createElement("div");page.className="alp-virtual-page";page.style.top=n*step+"px";page.style.height=(height+(skips.has(n)?gap:0))+"px";page.style.backgroundColor=/^#[0-9a-f]{6}$/i.test(data.designPageColor||"")?data.designPageColor:"#fff";if(data.designPageBorder)page.style.borderColor=data.designPageBorder;const label=document.createElement("span");label.className="alp-virtual-page-label";label.textContent="Seite "+(n+1);page.append(label);return page}));paper.dataset.alpPages=String(count)}
 return {count,height,step,width,top,bottom,large};
}
function alpLayoutPaper(paper,data){''')
rep('let _e=e(`div`,{class:`editor-stage writer-stage`},alpPageFrame,oe,A),','''const alpPageLayers=e("div",{class:"alp-page-layers","aria-hidden":"true"});alpPage.prepend(alpPageLayers);let alpFlowPending=false,alpLastWidth=0;
function alpScheduleFlow(){if(alpFlowPending)return;alpFlowPending=true;requestAnimationFrame(()=>{alpFlowPending=false;if(!i.isConnected||!i.clientWidth)return;alpLastWidth=i.clientWidth;const result=alpPageFlow(i,M,alpPageLayers);if(result)o.textContent=a()+" · "+result.count+(result.count===1?" Seite":" Seiten")})}
const alpResize=new ResizeObserver(()=>{if(!i.isConnected){alpResize.disconnect();return}if(i.clientWidth!==alpLastWidth)alpScheduleFlow()});alpResize.observe(i);i.addEventListener("load",alpScheduleFlow,true);i.addEventListener("input",alpScheduleFlow);requestAnimationFrame(alpScheduleFlow);
let _e=e(`div`,{class:`editor-stage writer-stage`},alpPageFrame,oe,A),''')
# j() executes before page layers initialized; schedule after next animation frame.
rep('A.textContent="@page { "+pageRules+" } @page writer-custom { "+pageRules+" }"','A.textContent="@page { "+pageRules+" } @page writer-custom { "+pageRules+" }";requestAnimationFrame(()=>alpScheduleFlow())')
rep('function alpSetWidth(full){_e.dataset.width=full?"full":"page";M.alpFullWidth=full;r.change()}','function alpSetWidth(full){_e.dataset.width=full?"full":"page";M.alpFullWidth=full;alpScheduleFlow();r.change()}')
# Remove transient visual layout properties in native print clone; source sanitizer already drops all unknown attributes.
rep('const copy=i.cloneNode(true);','const copy=i.cloneNode(true);copy.style.removeProperty("--alp-flow-min-height");for(const node of copy.querySelectorAll("[data-alp-flow-shift]")){node.removeAttribute("data-alp-flow-shift");node.style.removeProperty("--alp-flow-base");node.style.removeProperty("--alp-flow-shift")}')
# Print range for series: override beforeprint only while requested print job active.
rep('function alpPreparePrint(){','''function alpPreparePrint(){if(document.querySelector(".alp-merge-print"))return;''')
rep('openPrint:g,keepURL:','openPrint:g,keepURL:') if False else None
rep('e(r,M,G(i.innerHTML),Ue,e=>p(`insertText`,e),mode)','e(r,M,G(i.innerHTML),Ue,e=>p(`insertText`,e),mode,alpPrintLetters,alpPdfLetters)')
# Image styles, preserve sanitized data and export style through OOXML.
rep('let t=e.tagName===`IMG`?e.getAttribute(`src`):null','''const imageStyle=e.tagName==="IMG"&&["shadow","frame","rounded"].includes(e.dataset.alpImageStyle)?e.dataset.alpImageStyle:"";
let t=e.tagName===`IMG`?e.getAttribute(`src`):null''')
rep('e.setAttribute(`alt`,r||``);let[i,a,o]=n;','e.setAttribute(`alt`,r||``);if(imageStyle)e.dataset.alpImageStyle=imageStyle;let[i,a,o]=n;')
rep('function alpMoveImage(){','''function alpImageStyles(){
 if(!s?.isConnected){r.notice("Wähle zuerst ein Bild aus.");return}const image=s;
 alpChoice("Bildformatvorlagen",[["","Ohne Effekt"],["shadow","Schattenrechteck, zentriert"],["frame","Einfacher Rahmen"],["rounded","Abgerundete Ecken"]],value=>{if(value)image.dataset.alpImageStyle=value;else delete image.dataset.alpImageStyle;i.dispatchEvent(new Event("input"))});
}
function alpMoveImage(){''')
rep('alpButton("Bild verschieben","↕",alpMoveImage))','alpButton("Bild verschieben","↕",alpMoveImage),alpButton("Bildformatvorlagen","▧",alpImageStyles))')
# Global author settings stored via the same app settings store as existing writer defaults.
rep('let i=Wn(e,t,n);if(e===`writer`&&X.writerDefaults){let e=X.writerDefaults;','let i=Wn(e,t,n);if(e===`writer`&&X.writerDefaults){let e=X.writerDefaults;if(e.userName&&!n?.alpProperties?.author)i.data.alpProperties={...(i.data.alpProperties||{}),author:e.userName};')
rep('function alpProperties(){','''function alpUserName(){
 const input=e("input",{maxlength:100,"aria-label":"Benutzername",value:r.writerDefaults?.userName||""});
 r.show("Benutzername",e("form",{class:"writer-bands-form",onsubmit:async ev=>{ev.preventDefault();const name=input.value.trim();if(!name){r.notice("Bitte einen Namen eingeben.");return}try{await r.saveWriterDefaults({userName:name});M.alpProperties={...(M.alpProperties||{}),author:name};alpRefreshFields(i);ie();i.dispatchEvent(new Event("input"));r.close();r.notice("Benutzername für neue und das aktuelle Dokument gespeichert.")}catch(err){r.notice(err.message)}}},e("label",{},"Benutzername",input),e("small",{},"Wird für neue Dokumente und das aktuelle Dokument als Autor verwendet."),e("button",{type:"submit",class:"primary"},"Speichern")));
}
function alpProperties(){''')
# use exact context property name (writer defaults)
rep('properties:alpProperties,printFormat:','properties:alpProperties,userName:alpUserName,printFormat:')
rep('action(t("Dokumenteigenschaften",d.properties),"ⓘ","Autor, Titel und weitere Felder"),action(closeButton','action(t("Dokumenteigenschaften",d.properties),"ⓘ","Autor, Titel und weitere Felder"),action(t("Benutzername",d.userName),"●","Persönliche Writer-Einstellungen"),action(closeButton')
# Offline editor proofreading: generic repeated words and punctuation; common German misspellings; native spellcheck remains.
rep('function alpStats(){',r'''function alpCheckText(){
 const known={vortiele:"Vorteile",vorraus:"voraus",vorraussichtlich:"voraussichtlich",wiederspruch:"Widerspruch",wiedersprechen:"widersprechen",standart:"Standard",standarts:"Standards",durschnitt:"Durchschnitt",durschnittlich:"durchschnittlich",warscheinlich:"wahrscheinlich",warschneinlich:"wahrscheinlich",vieleicht:"vielleicht",leuft:"läuft",entwiklung:"Entwicklung",entwikeln:"entwickeln",adressse:"Adresse",addresse:"Adresse",adressieren:"adressieren",intressant:"interessant",interresant:"interessant",seperat:"separat",nähmlich:"nämlich",maschiene:"Maschine",rhytmus:"Rhythmus",rückwährts:"rückwärts",agument:"Argument",defenitiv:"definitiv",dilletant:"Dilettant",resourcen:"Ressourcen",wiederhohlen:"wiederholen",angagiert:"engagiert",garnicht:"gar nicht",soviele:"so viele",soviel:"so viel",wiederrum:"wiederum"};
 function findings(){
  const result=[],walk=document.createTreeWalker(i,NodeFilter.SHOW_TEXT,{acceptNode:node=>node.parentElement.closest("[contenteditable=false]")?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});let nodes=[];while(walk.nextNode())nodes.push(walk.currentNode);
  const runs=[];let last=null;for(const node of nodes){const block=node.parentElement.closest("p,div,h1,h2,h3,h4,h5,h6,li,td,th,blockquote")||i;if(last!==block){runs.push({text:"",nodes:[]});last=block}const run=runs.at(-1),start=run.text.length;run.text+=node.data;run.nodes.push({node,start,end:run.text.length})}
  const push=(run,start,end,replacement,label)=>{const a=run.nodes.find(x=>x.start<=start&&x.end>start),b=run.nodes.find(x=>x.start<end&&x.end>=end);if(!a||!b)return;const range=document.createRange();range.setStart(a.node,start-a.start);range.setEnd(b.node,end-b.start);result.push({range,original:run.text.slice(start,end),replacement,label})};
  for(const run of runs){for(const match of run.text.matchAll(/\b([\p{L}]+)[ \t]+\1\b/giu))push(run,match.index,match.index+match[0].length,match[1],"Wortwiederholung");if((M.proofLanguage||i.lang||"de").startsWith("de"))for(const word of run.text.matchAll(/[\p{L}]+/gu)){const value=known[word[0].toLowerCase()];if(value&&value.toLowerCase()!==word[0].toLowerCase())push(run,word.index,word.index+word[0].length,/^[A-ZÄÖÜ]/.test(word[0])?value[0].toUpperCase()+value.slice(1):value,"Möglicher Rechtschreibfehler")}for(const match of run.text.matchAll(/[^\s][ \t]+[,;!?]/g))push(run,match.index+1,match.index+match[0].length-1,"","Leerzeichen vor Satzzeichen")}
  return result.slice(0,200);
 }
 function show(){const issues=findings();r.show("Rechtschreibung und Grammatik",e("div",{class:"alp-feature-list"},e("p",{},issues.length?issues.length+" Hinweise gefunden.":"Keine Auffälligkeiten in den geprüften Regeln gefunden."),e("small",{},"Offline-Regelprüfung für Wortwiederholungen, typische Schreibfehler und Satzzeichen. Weitere Wörter markiert die Rechtschreibprüfung des Browsers; kein vollständiges Grammatik-Wörterbuch."),...issues.map(issue=>e("div",{class:"alp-feature-row"},e("div",{},e("strong",{},issue.label),e("p",{},issue.original+" → "+issue.replacement)),e("button",{type:"button",onclick:()=>{r.close();i.focus();const sel=getSelection();sel.removeAllRanges();sel.addRange(issue.range);issue.range.startContainer.parentElement.scrollIntoView({block:"center"})}},"Anzeigen"),e("button",{type:"button",onclick:()=>{if(i.contains(issue.range.commonAncestorContainer)){p("insertText",issue.replacement,issue.range);show()}}},"Korrigieren")))))}
 show();
}
function alpStats(){''')
rep('C(`Dokumentprüfung`,alpToggle("Rechtschreibprüfung"','C(`Dokumentprüfung`,alpButton("Rechtschreibung und Grammatik","ABC",alpCheckText),alpToggle("Rechtschreibprüfung"')
# Include PDF button as explicit direct download; PDF generated from an offscreen layout at 144 DPI.
rep('let Ht={Start:', '''function alpPrintLetters(letters){
 if(!letters.length)return;document.querySelectorAll(".alp-print-root").forEach(node=>node.remove());
 const sheet=e("section",{class:"alp-print-root alp-merge-print","aria-hidden":"true",style:"--print-left:0cm;--print-right:0cm"});
 for(const letter of letters){const data=letter.data,base={normal:1.4,narrow:.8,wide:2.4}[data.margin]||1.4,margin=Mt(data.margins)?data.margins:{top:base,right:base,bottom:base,left:base};const body=e("article",{class:"paper alp-merge-print-letter"});body.innerHTML=G(letter.html);ut(body,data.defaultFont);body.style.setProperty("--merge-margins",[margin.top,margin.right,margin.bottom,margin.left].map(x=>x+"cm").join(" "));if(data.header)body.prepend(e("div",{class:"alp-print-band"},data.header));if(data.footer)body.append(e("div",{class:"alp-print-band"},data.footer));sheet.append(body)}
 document.body.append(sheet);r.close();window.print();
}
async function alpPdfLetters(letters,fileName){
 if(!letters.length)return;
 const library=await dn(),pdf=await library.PDFDocument.create();pdf.setTitle(M.alpProperties?.title||r.name||"AlpineWriter");if(M.alpProperties?.author)pdf.setAuthor(M.alpProperties.author);
 const holder=e("div",{class:"alp-pdf-layout","aria-hidden":"true"});document.body.append(holder);
 try{
 for(const letter of letters){
 const data=letter.data,[cmW,cmH]=alpPaperDims(data),paper=e("article",{class:"paper alp-pdf-paper"});paper.innerHTML=G(letter.html);alpRenderNotes(paper);alpRefreshFields(paper);alpLayoutPaper(paper,data);ut(paper,data.defaultFont);alpApplyPage(paper);paper.style.width=cmW+"cm";paper.style.maxWidth="none";paper.style.margin="0";paper.style.border="0";paper.style.padding="var(--alp-margin-top) var(--alp-margin-right) var(--alp-margin-bottom) var(--alp-margin-left)";holder.replaceChildren(paper);await Promise.all([...paper.querySelectorAll("img")].map(img=>img.decode().catch(()=>{})));await document.fonts?.ready;
 const flow=alpPageFlow(paper,data,null);if(!flow)throw Error("PDF-Layout konnte nicht berechnet werden.");if(flow.count>100)throw Error("PDF-Direktexport ist auf 100 Seiten pro Schreiben begrenzt.");
 const origin=paper.getBoundingClientRect(),zoom=origin.width/paper.offsetWidth||1;
 const rect=b=>({x:(b.left-origin.left)/zoom,y:(b.top-origin.top)/zoom,w:b.width/zoom,h:b.height/zoom});
 const backgrounds=[],pictures=[],runs=[];
 for(const node of paper.querySelectorAll("*")){
  if(node.hasAttribute("data-page-break"))continue;
  const cs=getComputedStyle(node),b=rect(node.getBoundingClientRect());if(b.w<=0||b.h<=0)continue;
  if(cs.backgroundColor!=="rgba(0, 0, 0, 0)"&&cs.backgroundColor!=="transparent")backgrounds.push({b,color:cs.backgroundColor});
  if(node.matches("td,th")||node.style.border){for(const side of ["Top","Right","Bottom","Left"]){const weight=parseFloat(cs["border"+side+"Width"]);if(weight>0)backgrounds.push({b,side,weight,color:cs["border"+side+"Color"]})}}
  if(node.tagName==="IMG"&&node.complete&&node.naturalWidth)pictures.push({node,b});
 }
 const walker=document.createTreeWalker(paper,NodeFilter.SHOW_TEXT,{acceptNode:n=>NodeFilter.FILTER_ACCEPT});
 while(walker.nextNode()){const node=walker.currentNode,cs=getComputedStyle(node.parentElement),font=[cs.fontStyle,cs.fontWeight,cs.fontSize,cs.fontFamily].join(" "),range=document.createRange();let current=null;
 for(let j=0;j<node.length;){const char=String.fromCodePoint(node.data.codePointAt(j)),end=j+char.length;range.setStart(node,j);range.setEnd(node,end);const b=range.getBoundingClientRect(),pos=rect(b);if(b.width>0&&b.height>0){if(current&&Math.abs(current.y-pos.y)<1.5&&Math.abs(current.x+current.w-pos.x)<2){current.text+=char;current.w=pos.x+pos.w-current.x}else{current={...pos,text:char,font,color:cs.color,decoration:cs.textDecorationLine,size:parseFloat(cs.fontSize)};runs.push(current)}}j=end}
 }
 for(let page=0;page<flow.count;page++){
 const scale=1.5,canvas=document.createElement("canvas");canvas.width=Math.ceil(flow.width*scale);canvas.height=Math.ceil(flow.height*scale);const ctx=canvas.getContext("2d");ctx.scale(scale,scale);ctx.fillStyle=/^#[0-9a-f]{6}$/i.test(data.designPageColor||"")?data.designPageColor:"#fff";ctx.fillRect(0,0,flow.width,flow.height);const start=page*flow.step;ctx.save();ctx.translate(0,-start);ctx.beginPath();ctx.rect(0,start,flow.width,flow.height);ctx.clip();
 for(const item of backgrounds){const {b,color,side,weight}=item;if(b.y+b.h<start||b.y>start+flow.height)continue;ctx.fillStyle=color;if(!side)ctx.fillRect(b.x,b.y,b.w,b.h);else if(side==="Top")ctx.fillRect(b.x,b.y,b.w,weight);else if(side==="Bottom")ctx.fillRect(b.x,b.y+b.h-weight,b.w,weight);else if(side==="Left")ctx.fillRect(b.x,b.y,weight,b.h);else ctx.fillRect(b.x+b.w-weight,b.y,weight,b.h)}
 for(const {node,b} of pictures){if(b.y+b.h<start||b.y>start+flow.height)continue;ctx.save();if(node.dataset.alpImageStyle==="shadow"){ctx.shadowBlur=6;ctx.shadowOffsetY=3;ctx.shadowColor="#0007"}ctx.drawImage(node,b.x,b.y,b.w,b.h);ctx.restore();if(node.dataset.alpImageStyle==="frame"){ctx.strokeStyle="#34475c";ctx.strokeRect(b.x,b.y,b.w,b.h)}}
 for(const run of runs){if(run.y+run.h<start||run.y>start+flow.height)continue;ctx.font=run.font;ctx.fillStyle=run.color;ctx.textBaseline="alphabetic";const baseline=run.y+run.h/2+run.size*.34;ctx.fillText(run.text,run.x,baseline);if(run.decoration?.includes("underline"))ctx.fillRect(run.x,baseline+1,run.w,1);if(run.decoration?.includes("line-through"))ctx.fillRect(run.x,baseline-run.size*.35,run.w,1)}
 ctx.restore();ctx.font="12px Arial";ctx.fillStyle="#334155";const x=parseFloat(getComputedStyle(paper).paddingLeft)||0;if(data.header)ctx.fillText(data.header,x,Math.max(15,flow.top*.65));const footer=[data.footer,data.alpFooterAuthor?data.alpProperties?.author:""].filter(Boolean).join(" · ");if(footer)ctx.fillText(footer,x,flow.height-Math.max(12,flow.bottom*.35));if(data.alpPageNumber){ctx.textAlign=data.alpPageNumber;ctx.fillText(String(page+1),data.alpPageNumber==="right"?flow.width-x:data.alpPageNumber==="center"?flow.width/2:x,flow.height-10)}
 const bytes=await new Promise((resolve,reject)=>canvas.toBlob(blob=>blob?blob.arrayBuffer().then(resolve,reject):reject(Error("PDF-Seite konnte nicht gerendert werden.")),"image/png"));const image=await pdf.embedPng(bytes),out=pdf.addPage([cmW*72/2.54,cmH*72/2.54]);out.drawImage(image,{x:0,y:0,width:out.getWidth(),height:out.getHeight()});canvas.width=1;canvas.height=1;
 }
 }
 n(fileName+".pdf",await pdf.save(),"application/pdf");
 }finally{holder.remove()}
}
async function alpSavePDF(){try{r.notice("PDF wird erstellt …");await alpPdfLetters([{data:M,html:G(i.innerHTML)}],r.name);r.notice("PDF gespeichert. Für durchsuchbaren Text und exakte Druckformatierung verwende Drucken / PDF.")}catch(error){r.notice(error.message)}}
let Ht={Start:''')
rep('Ot(`DOCX speichern`,`DOCX`,`Word-Datei (.docx)`,()=>Ut[`Word-Datei (.docx)`]().catch(e=>r.notice(e.message)))','Ot(`DOCX speichern`,`DOCX`,`Word-Datei (.docx)`,()=>Ut[`Word-Datei (.docx)`]().catch(e=>r.notice(e.message))),Ot("PDF speichern","PDF","PDF-Datei speichern",alpSavePDF)')
rep('Ut={"Word-Datei (.docx)":','Ut={"PDF-Datei (.pdf)":alpSavePDF,"Word-Datei (.docx)":')
rep('["↓","⇩","✎","W","T","‹›","▤"][index]','["↓","⇩","✎","▤","W","T","‹›","▤"][index]')
rep('"Dokumenttitel ändern","Als bearbeitbares Word-Dokument"','"Dokumenttitel ändern","PDF-Datei direkt speichern (Bildlayout)","Als bearbeitbares Word-Dokument"')
# native docx picture effects: use OOXML postprocessing drawing shape, retain effect when exporting, support native round geometry.
dr('async function S_(e){let t=[],n=[],notes={};','async function S_(e){let t=[],n=[],notes={};')
dr('return Tp.toBlob(new Wf({creator:','return alpApplyPictureEffects(await Tp.toBlob(new Wf({creator:')
dr('numbering:{config:n},footnotes:notes,sections:t}))}','numbering:{config:n},footnotes:notes,sections:t})),e)}')
dr('function C_(e,t){return S_','''async function alpApplyPictureEffects(blob,docs){
 const styles=[];for(const entry of docs){const tpl=document.createElement("template");tpl.innerHTML=entry.html;for(const image of tpl.content.querySelectorAll("img"))styles.push(image.dataset.alpImageStyle||"")}
 if(!styles.some(Boolean))return blob;const zip=await v.default.loadAsync(await blob.arrayBuffer()),file=zip.file("word/document.xml"),xml=c_(await file.async("string")),ns="http://schemas.openxmlformats.org/drawingml/2006/main",picNS="http://schemas.openxmlformats.org/drawingml/2006/picture";
 const create=(name,attrs={})=>{const el=xml.createElementNS(ns,"a:"+name);for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v);return el};
 [...xml.getElementsByTagNameNS(picNS,"pic")].forEach((pic,index)=>{const style=styles[index],sp=pic.getElementsByTagNameNS(picNS,"spPr")[0];if(!sp||!style)return;if(style==="shadow"){const effects=create("effectLst"),shadow=create("outerShdw",{blurRad:"50800",dist:"25400",dir:"5400000",algn:"ctr",rotWithShape:"0"}),color=create("srgbClr",{val:"000000"});color.append(create("alpha",{val:"45000"}));shadow.append(color);effects.append(shadow);sp.append(effects)}else if(style==="frame"){const line=create("ln",{w:"19050"}),fill=create("solidFill");fill.append(create("srgbClr",{val:"34475C"}));line.append(fill);sp.append(line)}else if(style==="rounded"){const geo=sp.getElementsByTagNameNS(ns,"prstGeom")[0];if(geo)geo.setAttribute("prst","roundRect")}});
 zip.file("word/document.xml",new XMLSerializer().serializeToString(xml));return zip.generateAsync({type:"blob",mimeType:"application/vnd.openxmlformats-officedocument.wordprocessingml.document"});
}
function C_(e,t){return S_''')
# merge recipient range for direct PDF and native print, plus DOCX selected.
mr('function d(n,c,l,d,f,mode){','function d(n,c,l,d,f,mode,printLetters,savePDF){')
mr('D=o(`div`,{class:`writer-merge-controls`,hidden:!0},g,C,h,w,T,E);','''start=o("input",{type:"number",min:1,value:1,"aria-label":"Von Datensatz"}),end=o("input",{type:"number",min:1,value:1,"aria-label":"Bis Datensatz"}),range=()=>{const from=start.valueAsNumber,to=end.valueAsNumber;if(!Number.isInteger(from)||!Number.isInteger(to)||from<1||to>y.rows.length||from>to){v.textContent="Ungültiger Empfängerbereich.";return null}return Array.from({length:to-from+1},(_,idx)=>x(from-1+idx))},rangePrint=s("Auswahl drucken",()=>{const letters=range();if(letters)printLetters(letters)}),rangePDF=s("Auswahl als PDF speichern",async()=>{const letters=range();if(!letters)return;rangePDF.disabled=true;v.textContent="PDF wird erstellt …";try{await savePDF(letters,n.name+"-Serienbriefe-"+start.value+"-"+end.value);v.textContent="PDF gespeichert."}catch(err){v.textContent=err.message}finally{rangePDF.disabled=false}}),rangeDocx=s("Auswahl als DOCX",()=>O("range")),D=o(`div`,{class:`writer-merge-controls`,hidden:!0},g,C,h,w,T,E,o("label",{},"Von",start),o("label",{},"Bis",end),rangePrint,rangePDF,rangeDocx);''')
mr('if(r===`combined`){','if(r==="range"){const letters=range();if(letters)t(s+"-Auswahl.docx",await u(letters),p);else return}else if(r===`combined`){')
mr('D.hidden=_.hidden=!1,S()','start.max=end.max=y.rows.length;start.value=1;end.value=y.rows.length;D.hidden=_.hidden=!1,S()')
# update version and all references; service worker update cache
s=s.replace('`0.1.31`','`0.1.32`').replace('"Version 0.1.31"','"Version 0.1.32"')
js.write_text(s);docx.write_text(d);merge.write_text(m)
overlay='''
@media screen {
 .alp-page-layers{position:absolute;inset:0;pointer-events:none;z-index:0}
 .alp-virtual-page{position:absolute;left:0;right:0;border:1px solid #cbd5e1;box-shadow:0 2px 6px #0e25451a;box-sizing:border-box}
 .alp-virtual-page-label{position:absolute;bottom:2px;right:7px;font:10px Arial,sans-serif;color:#67788a;pointer-events:none}
 .writer-stage .paper.alp-layout-paper{position:relative;z-index:1;min-height:var(--alp-flow-min-height,0px);aspect-ratio:auto;background-color:transparent!important;box-shadow:none;border:0;overflow:visible}
 .writer-stage .paper.alp-layout-paper [data-page-break]{height:0!important;margin:0!important;border:0!important}
 .writer-stage .paper.alp-layout-paper [data-alp-flow-shift],.alp-pdf-paper [data-alp-flow-shift]{margin-top:calc(var(--alp-flow-base,0px) + var(--alp-flow-shift,0px))!important}
 .alp-vertical-ruler{z-index:2}
 .alp-pdf-layout{position:fixed;left:-20000px;top:0;opacity:0;pointer-events:none;z-index:-1}
 .alp-pdf-paper{box-sizing:border-box;min-height:var(--alp-flow-min-height,0px);overflow:visible!important}
 .alp-pdf-paper [data-page-break]{height:0!important;margin:0!important;border:0!important}
 .suite-writer .writer-toolbar[data-writer-tab="Einfügen"] [data-group="Illustrationen"] .writer-group-controls{grid-template-columns:repeat(2,max-content)}
}
.paper img[data-alp-image-style="shadow"]{box-shadow:0 3px 8px #0007}
.paper img[data-alp-image-style="frame"]{outline:2px solid #34475c;outline-offset:-2px}
.paper img[data-alp-image-style="rounded"]{border-radius:8px}
.writer-merge-controls label{display:flex;align-items:center;gap:4px}
.writer-merge-controls input[type=number]{width:70px}
@media print{
 .alp-page-layers{display:none!important}
 .alp-merge-print .alp-merge-print-letter{box-sizing:border-box;width:100%;margin:0;padding:var(--merge-margins)!important;break-after:page;box-shadow:none;border:0;max-width:none;min-height:0}
 .alp-merge-print .alp-merge-print-letter:last-child{break-after:auto}
}
'''
css.write_text(css.read_text()+"\n"+overlay)
renames={p.name:p.name.replace("-0131.","-0132.") for p in (js,css,docx)}
renames[merge.name]=merge.stem+"-0132"+merge.suffix
for p in list(assets.glob("*.js"))+list(assets.glob("*.css"))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,docx,merge):p.rename(p.with_name(renames[p.name]))
data= re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0132-"+hashlib.sha256((s+overlay).encode()).hexdigest()[:10]+m[2],sw.read_text());sw.write_text(data)
assert all((root/p).is_file() for p in json.loads(re.search(r"const files = (\[.*?\]);",data).group(1)))
