/* Local PDF tools. No document data leaves the browser. */
const root=new URL('./',import.meta.url);
export const esc=s=>String(s).replace(/[\x00-\x08\x0b\x0c\x0e-\x1f]/g,'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'}[c]));
export async function pageRows(pdf){
 const pages=[];
 for(let i=1;i<=pdf.numPages;i++){
  const p=await pdf.getPage(i),v=p.getViewport({scale:1}),items=(await p.getTextContent()).items.filter(t=>t.str?.trim()&&t.transform).map(t=>{const [x,y]=v.convertToViewportPoint(t.transform[4],t.transform[5]);return {text:t.str,x,y,w:t.width,h:t.height||10}});
  items.sort((a,b)=>a.y-b.y||a.x-b.x);const rows=[];
  for(const it of items){let r=rows.at(-1);if(!r||Math.abs(r.y-it.y)>Math.max(3,it.h*.3)){r={y:it.y,items:[]};rows.push(r)}r.items.push(it)}
  pages.push(rows.map(r=>{const a=r.items.sort((a,b)=>a.x-b.x),cells=[];let end=-Infinity;for(const it of a){if(!cells.length||it.x-end>Math.max(12,it.h*1.6))cells.push(it.text);else cells[cells.length-1]+=' '+it.text;end=it.x+it.w}return cells}))
 }
 return pages
}
export async function docxExport(rows){
 const {default:Zip}=await import('./jszip.min-Brn995oq.js'),z=new Zip();
 z.file('[Content_Types].xml','<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>');
 z.file('_rels/.rels','<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>');
 z.file('word/document.xml','<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'+rows.map(r=>r.map(c=>'<w:p><w:r><w:t xml:space="preserve">'+esc(c.join('    '))+'</w:t></w:r></w:p>').join('')).join('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')+'<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134"/></w:sectPr></w:body></w:document>');
 return z.generateAsync({type:'uint8array',compression:'DEFLATE'})
}
export async function xlsxExport(rows){
 const l=await import('./xlsx-CxqyHnLP.js'),b=l.utils.book_new();
 rows.forEach((r,i)=>l.utils.book_append_sheet(b,l.utils.aoa_to_sheet(r.length?r:[['Keine Textebene']]),'Seite '+(i+1)));
 return l.writeXLSX(b,{type:'array',compression:true})
}
const loadedScripts=new Map();
export function loadScript(path){if(!loadedScripts.has(path)){loadedScripts.set(path,new Promise((resolve,reject)=>{const s=document.createElement('script');s.src=new URL(path,root).href;s.onload=resolve;s.onerror=()=>reject(Error('Lokale Komponente konnte nicht geladen werden.'));document.head.append(s)}).catch(e=>{loadedScripts.delete(path);throw e}))}return loadedScripts.get(path)}
export async function renderPageImage(pdf,i,maxScale=2.5,maxPixels=8e6){
 const p=await pdf.getPage(i),base=p.getViewport({scale:1}),v=p.getViewport({scale:Math.min(maxScale,Math.sqrt(maxPixels/(base.width*base.height)))}),c=document.createElement('canvas');c.width=Math.ceil(v.width);c.height=Math.ceil(v.height);const cx=c.getContext('2d',{alpha:false});
 await p.render({canvas:c,canvasContext:cx,viewport:v,background:'white',annotationMode:1}).promise;
 return {canvas:c,viewport:v,width:base.width,height:base.height}
}
export async function pptxExport(pdf,progress){
 await loadScript('pdf-tools/pptxgen.bundle.js');const ppt=new globalThis.PptxGenJS();ppt.layout='LAYOUT_WIDE';ppt.author='AlpineOffice';
 for(let i=1;i<=pdf.numPages;i++){progress?.(i,pdf.numPages);const {canvas,width,height}=await renderPageImage(pdf,i,1.8);const slide=ppt.addSlide(),f=Math.min(13.333333/width,7.5/height),w=width*f,h=height*f;slide.addImage({data:canvas.toDataURL('image/jpeg',.9),x:(13.333333-w)/2,y:(7.5-h)/2,w,h});canvas.width=1}
 return ppt.write({outputType:'uint8array'})
}
export async function ocrPage(pdf,i,lang,progress){
 await loadScript('pdf-tools/tesseract.min.js');const {canvas,viewport,width,height}=await renderPageImage(pdf,i,3,10e6);
 const base=new URL('pdf-tools/',root),worker=await globalThis.Tesseract.createWorker(lang,1,{workerPath:new URL('worker.min.js',base).href,corePath:new URL('core/',base).href,langPath:new URL('lang/',base).href,workerBlobURL:false,logger:m=>progress?.(m.status,m.progress)});
 try{const r=await worker.recognize(canvas);return {text:r.data.text,words:r.data.words||[],canvas,viewport,width,height}}finally{await worker.terminate()}
}
export async function ocrPdf(lib,result,text){
 const d=await lib.PDFDocument.create(),p=d.addPage([result.width,result.height]),font=await d.embedFont(lib.StandardFonts.Helvetica),img=await d.embedJpg(result.canvas.toDataURL('image/jpeg',.95));p.drawImage(img,{x:0,y:0,width:result.width,height:result.height});
 // Invisible, searchable word layer; recognized glyphs may be limited to WinAnsi.
 const clean=s=>Array.from(s).filter(c=>{try{font.encodeText(c);return true}catch{return false}}).join('');
 if(text===result.text&&result.words.length){for(const word of result.words){const b=word.bbox,t=clean(word.text);if(!t||!b)continue;const x=b.x0/result.canvas.width*result.width,y=result.height-b.y1/result.canvas.height*result.height,w=(b.x1-b.x0)/result.canvas.width*result.width,h=(b.y1-b.y0)/result.canvas.height*result.height;const size=Math.max(1,Math.min(h,w/Math.max(.01,font.widthOfTextAtSize(t,1))));p.drawText(t,{x,y,size,font,opacity:0})}}
 else{const lines=clean(text).split('\n');for(let i=0;i<lines.length;i++)if(lines[i])p.drawText(lines[i],{x:2,y:Math.max(2,result.height-12*(i+1)),size:10,font,opacity:0,maxWidth:result.width-4})}
 return d.save()
}
export async function rasterCopy(pdf,lib,{quality=.85,masks=[],scale=2.5,progress}={}){
 const out=await lib.PDFDocument.create();
 for(let i=1;i<=pdf.numPages;i++){progress?.(i,pdf.numPages);const {canvas,viewport,width,height}=await renderPageImage(pdf,i,scale),c=canvas.getContext('2d');c.fillStyle='#000';for(const mask of masks.filter(m=>m.page===i)){const [a,b]=[viewport.convertToViewportPoint(mask.x,mask.y),viewport.convertToViewportPoint(mask.x+mask.w,mask.y+mask.h)];const x=Math.floor(Math.min(a[0],b[0]))-2,y=Math.floor(Math.min(a[1],b[1]))-2,w=Math.ceil(Math.abs(a[0]-b[0]))+4,h=Math.ceil(Math.abs(a[1]-b[1]))+4;c.fillRect(x,y,w,h)}
 const png=masks.length>0,raw=canvas.toDataURL(png?'image/png':'image/jpeg',quality),img=await (png?out.embedPng(raw):out.embedJpg(raw)),p=out.addPage([width,height]);p.drawImage(img,{x:0,y:0,width,height});canvas.width=1}
 return out.save()
}
export function addComment(doc,p,lib,{x,y,text,author,color}){
 const n=lib.PDFName.of,a=doc.context.obj({Type:n('Annot'),Subtype:n('Text'),Rect:[x,y,x+22,y+22],Contents:lib.PDFHexString.fromText(text),T:lib.PDFHexString.fromText(author),C:color,Name:n('Comment'),F:4,M:lib.PDFString.fromDate(new Date())});
 p.node.addAnnot(doc.context.register(a))
}
export function comments(doc,lib){const n=lib.PDFName.of,out=[];doc.getPages().forEach((p,page)=>{const a=p.node.Annots();if(!a)return;for(let i=0;i<a.size();i++){const d=doc.context.lookup(a.get(i));if(!(d instanceof lib.PDFDict)||d.get(n('Subtype'))?.toString()!=='/Text')continue;out.push({page:page+1,index:i,text:d.lookup(n('Contents'))?.decodeText?.()||'',author:d.lookup(n('T'))?.decodeText?.()||''})}});return out}
