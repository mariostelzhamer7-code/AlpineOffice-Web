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

// Lossless layout preservation for Word as full-page images; original text remains available via the editable export.
export async function docxImageExport(pdf,progress){
 const {default:Zip}=await import('./jszip.min-Brn995oq.js'),z=new Zip(),rels=[],sections=[];
 z.file('[Content_Types].xml','<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="jpeg" ContentType="image/jpeg"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>');
 z.file('_rels/.rels','<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>');
 for(let i=1;i<=pdf.numPages;i++){
  progress?.(i,pdf.numPages);const {canvas,width,height}=await renderPageImage(pdf,i,2.5);
  const bytes=canvas.toDataURL('image/jpeg',.95).split(',')[1];z.file('word/media/page'+i+'.jpeg',bytes,{base64:true});canvas.width=1;
  rels.push('<Relationship Id="rId'+i+'" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/page'+i+'.jpeg"/>');
  // One short paragraph per page, with a 10pt safety margin for Word's line metrics.
  const w=Math.round(width*20),h=Math.round(height*20),f=Math.min((width-2)/width,(height-12)/height),cx=Math.round(width*f*12700),cy=Math.round(height*f*12700);
  const p='<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr><w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="'+cx+'" cy="'+cy+'"/><wp:docPr id="'+i+'" name="PDF-Seite '+i+'"/><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="'+i+'" name="Seite '+i+'"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rId'+i+'"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="'+cx+'" cy="'+cy+'"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>';
  const sect='<w:sectPr><w:type w:val="nextPage"/><w:pgSz w:w="'+w+'" w:h="'+h+'"'+(width>height?' w:orient="landscape"':'')+'/><w:pgMar w:top="0" w:left="0" w:bottom="0" w:right="0" w:header="0" w:footer="0" w:gutter="0"/></w:sectPr>';
  sections.push(p+(i===pdf.numPages?sect:'<w:p><w:pPr><w:spacing w:after="0" w:line="20" w:lineRule="exact"/>'+sect+'</w:pPr></w:p>'))
 }
 z.file('word/_rels/document.xml.rels','<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+rels.join('')+'</Relationships>');
 z.file('word/document.xml','<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><w:body>'+sections.join('')+'</w:body></w:document>');
 return z.generateAsync({type:'uint8array',compression:'DEFLATE'})
}

// Infer consistent columns from positioned text instead of shifting cells left on short rows.
export async function alignedRows(pdf){
 const pages=[];
 for(let i=1;i<=pdf.numPages;i++){
  const p=await pdf.getPage(i),v=p.getViewport({scale:1}),items=(await p.getTextContent()).items.filter(t=>t.str?.trim()&&t.transform).map(t=>{const [x,y]=v.convertToViewportPoint(t.transform[4],t.transform[5]);return{text:t.str,x,y,w:t.width,h:t.height||10}}).sort((a,b)=>a.y-b.y||a.x-b.x);
  const lines=[];for(const it of items){let row=lines.at(-1);if(!row||Math.abs(row.y-it.y)>Math.max(3,it.h*.3)){row={y:it.y,items:[]};lines.push(row)}row.items.push(it)}
  const rows=lines.map(r=>{const cells=[];let end=-Infinity;for(const it of r.items.sort((a,b)=>a.x-b.x)){if(!cells.length||it.x-end>Math.max(12,it.h*1.6))cells.push({x:it.x,text:it.text});else cells.at(-1).text+=' '+it.text;end=it.x+it.w}return cells});
  const anchors=[];for(const cell of rows.flat().sort((a,b)=>a.x-b.x)){const prev=anchors.at(-1);if(prev&&Math.abs(prev.x-cell.x)<15){prev.x=(prev.x*prev.n+cell.x)/(++prev.n)}else anchors.push({x:cell.x,n:1})}
  pages.push(rows.map(row=>{const values=Array(anchors.length).fill('');for(const c of row){let ix=0;for(let j=1;j<anchors.length;j++)if(Math.abs(anchors[j].x-c.x)<Math.abs(anchors[ix].x-c.x))ix=j;values[ix]=(values[ix]?values[ix]+' ':'')+c.text}return values}))
 }
 return pages
}
export async function editableSlides(pdf,progress){
 await loadScript('pdf-tools/pptxgen.bundle.js');const ppt=new globalThis.PptxGenJS();ppt.layout='LAYOUT_WIDE';ppt.author='AlpineOffice';
 for(let i=1;i<=pdf.numPages;i++){
  progress?.(i,pdf.numPages);const p=await pdf.getPage(i),v=p.getViewport({scale:1}),t=await p.getTextContent(),s=ppt.addSlide(),f=Math.min(13.333333/v.width,7.5/v.height),ox=(13.333333-v.width*f)/2,oy=(7.5-v.height*f)/2;
  for(const item of t.items){if(!item.str?.trim()||!item.transform)continue;const [x,y]=v.convertToViewportPoint(item.transform[4],item.transform[5]),fs=Math.max(5,Math.min(96,(item.height||10)*f*72)),family=t.styles[item.fontName]?.fontFamily||'Arial';s.addText(item.str,{x:Math.max(0,ox+x*f),y:Math.max(0,oy+(y-(item.height||10))*f),w:Math.max(.15,(item.width+10)*f),h:Math.max(.12,(item.height||10)*f*1.3),fontSize:fs,fontFace:/serif/i.test(family)&&!/sans/i.test(family)?'Times New Roman':'Arial',margin:0,breakLine:false,valign:'mid',fit:'shrink',color:'202833'})}
 }
 return ppt.write({outputType:'uint8array'})
}

// LCMS-generated sRGB ICC profile. Raster pages contain RGB JPEG images and no fonts/forms.
const srgbICC="AAACTGxjbXMEQAAAbW50clJHQiBYWVogB+oADAAWABAAEAAgYWNzcEFQUEwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPbWAAEAAAAA0y1sY21zAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAALZGVzYwAAAQgAAAA2Y3BydAAAAUAAAABMd3RwdAAAAYwAAAAUY2hhZAAAAaAAAAAsclhZWgAAAcwAAAAUYlhZWgAAAeAAAAAUZ1hZWgAAAfQAAAAUclRSQwAAAggAAAAgZ1RSQwAAAggAAAAgYlRSQwAAAggAAAAgY2hybQAAAigAAAAkbWx1YwAAAAAAAAABAAAADGVuVVMAAAAaAAAAHABzAFIARwBCACAAYgB1AGkAbAB0AC0AaQBuAABtbHVjAAAAAAAAAAEAAAAMZW5VUwAAADAAAAAcAE4AbwAgAGMAbwBwAHkAcgBpAGcAaAB0ACwAIAB1AHMAZQAgAGYAcgBlAGUAbAB5WFlaIAAAAAAAAPbWAAEAAAAA0y1zZjMyAAAAAAABDEIAAAXe///zJQAAB5MAAP2Q///7of///aIAAAPcAADAblhZWiAAAAAAAABvoAAAOPUAAAOQWFlaIAAAAAAAACSfAAAPhAAAtsNYWVogAAAAAAAAYpcAALeHAAAY2XBhcmEAAAAAAAMAAAACZmYAAPKnAAANWQAAE9AAAApbY2hybQAAAAAAAwAAAACj1wAAVHsAAEzNAACZmgAAJmYAAA9c";
export async function archivePdf(pdf,lib,title,progress){
 const out=await lib.PDFDocument.create({updateMetadata:false}),now=new Date(),date=now.toISOString(),name=lib.PDFName.of;
 out.setTitle(title);out.setCreator('AlpineOffice');out.setProducer('AlpineOffice');out.setCreationDate(now);out.setModificationDate(now);
 const icc=out.context.flateStream(Uint8Array.from(atob(srgbICC),c=>c.charCodeAt(0)),{N:3,Alternate:name('DeviceRGB')});
 const iccRef=out.context.register(icc),intent=out.context.obj({Type:name('OutputIntent'),S:name('GTS_PDFA1'),OutputConditionIdentifier:lib.PDFString.of('sRGB'),Info:lib.PDFString.of('sRGB'),DestOutputProfile:iccRef});
 out.catalog.set(name('OutputIntents'),out.context.obj([out.context.register(intent)]));
 const xmp='<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?>\n<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about="" xmlns:pdfaid="http://www.aiim.org/pdfa/ns/id/" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:xmp="http://ns.adobe.com/xap/1.0/" xmlns:pdf="http://ns.adobe.com/pdf/1.3/"><pdfaid:part>2</pdfaid:part><pdfaid:conformance>B</pdfaid:conformance><dc:format>application/pdf</dc:format><dc:title><rdf:Alt><rdf:li xml:lang="x-default">'+esc(title)+'</rdf:li></rdf:Alt></dc:title><xmp:CreatorTool>AlpineOffice</xmp:CreatorTool><xmp:CreateDate>'+date+'</xmp:CreateDate><xmp:ModifyDate>'+date+'</xmp:ModifyDate><pdf:Producer>AlpineOffice</pdf:Producer></rdf:Description></rdf:RDF></x:xmpmeta>\n<?xpacket end="w"?>';
 out.catalog.set(name('Metadata'),out.context.register(out.context.stream(new TextEncoder().encode(xmp),{Type:name('Metadata'),Subtype:name('XML')})));
 for(let i=1;i<=pdf.numPages;i++){progress?.(i,pdf.numPages);const {canvas,width,height}=await renderPageImage(pdf,i,2.5);const img=await out.embedJpg(canvas.toDataURL('image/jpeg',.95)),p=out.addPage([width,height]);p.drawImage(img,{x:0,y:0,width,height});canvas.width=1}
 return out.save({useObjectStreams:false,addDefaultPage:false,updateFieldAppearances:false})
}

// Process selected pages sequentially with one local OCR worker, releasing each canvas.
export async function ocrPages(pdf,lib,ids,lang,progress){
 await loadScript('pdf-tools/tesseract.min.js');const base=new URL('pdf-tools/',root),out=await lib.PDFDocument.create(),texts=[];
 const worker=await globalThis.Tesseract.createWorker(lang,1,{workerPath:new URL('worker.min.js',base).href,corePath:new URL('core/',base).href,langPath:new URL('lang/',base).href,workerBlobURL:false,logger:m=>progress?.('OCR '+m.status,Math.round((m.progress||0)*100))});
 try{for(let k=0;k<ids.length;k++){const i=ids[k]+1;progress?.('Seite '+i+' ('+(k+1)+'/'+ids.length+')',0);const r=await renderPageImage(pdf,i,3,10e6);
  try{const recognized=await worker.recognize(r.canvas),result={...r,text:recognized.data.text,words:recognized.data.words||[]};texts.push('Seite '+i+'\n'+result.text);const pageDoc=await lib.PDFDocument.load(await ocrPdf(lib,result,result.text));out.addPage((await out.copyPages(pageDoc,[0]))[0])}finally{r.canvas.width=1;r.canvas.height=1}
 }}finally{await worker.terminate()}
 return {bytes:await out.save(),text:texts.join('\n\n\f\n\n')}
}

// Editable Word reconstruction: native paragraphs, inferred tables and separately movable images.
export async function docxReconstruct(pdf,doc,lib,scan,progress){
 const {default:Zip}=await import('./jszip.min-Brn995oq.js'),z=new Zip(),rels=[],body=[],all=await alignedRows(pdf);let imageId=0;
 z.file('[Content_Types].xml','<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="jpeg" ContentType="image/jpeg"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>');
 z.file('_rels/.rels','<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>');
 const para=t=>'<w:p><w:r><w:t xml:space="preserve">'+esc(t)+'</w:t></w:r></w:p>';
 const table=rows=>'<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:tblBorders>'+['top','left','bottom','right','insideH','insideV'].map(k=>'<w:'+k+' w:val="single" w:sz="4" w:color="B8C2CE"/>').join('')+'</w:tblBorders></w:tblPr><w:tblGrid>'+rows[0].map(()=>'<w:gridCol w:w="'+Math.floor(9500/rows[0].length)+'"/>').join('')+'</w:tblGrid>'+rows.map(r=>'<w:tr>'+r.map(t=>'<w:tc><w:tcPr><w:tcW w:w="0" w:type="auto"/></w:tcPr>'+para(t)+'</w:tc>').join('')+'</w:tr>').join('')+'</w:tbl>';
 for(let i=1;i<=pdf.numPages;i++){progress?.(i,pdf.numPages);let pending=[];const flush=()=>{if(pending.length>=2){const active=pending[0].map((_,j)=>j).filter(j=>pending.some(r=>r[j]));body.push(table(pending.map(r=>active.map(j=>r[j]||''))))}else for(const r of pending)body.push(para(r.filter(Boolean).join('    ')));pending=[]};
  for(const r of all[i-1]){if(r.filter(Boolean).length>=2){pending.push(r)}else{flush();body.push(para(r.filter(Boolean).join(' ')))}}flush();
  const objects=scan(doc,doc.getPage(i-1),lib,'image').filter(o=>Math.abs(o.angle)<.01&&!o.flip);
  if(objects.length){const rendered=await renderPageImage(pdf,i,2,8e6);try{for(const obj of objects.slice(0,100)){
    const a=rendered.viewport.convertToViewportPoint(obj.x,obj.y),b=rendered.viewport.convertToViewportPoint(obj.x+obj.width,obj.y+obj.height),x=Math.max(0,Math.floor(Math.min(a[0],b[0]))),y=Math.max(0,Math.floor(Math.min(a[1],b[1]))),w=Math.min(rendered.canvas.width-x,Math.ceil(Math.abs(a[0]-b[0]))),h=Math.min(rendered.canvas.height-y,Math.ceil(Math.abs(a[1]-b[1])));if(w<2||h<2)continue;
    const c=document.createElement('canvas');c.width=w;c.height=h;c.getContext('2d').drawImage(rendered.canvas,x,y,w,h,0,0,w,h);const id=++imageId,f=Math.min(1,450/obj.width,600/obj.height),cx=Math.round(obj.width*f*12700),cy=Math.round(obj.height*f*12700);z.file('word/media/image'+id+'.jpeg',c.toDataURL('image/jpeg',.92).split(',')[1],{base64:true});c.width=1;
    rels.push('<Relationship Id="rId'+id+'" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image'+id+'.jpeg"/>');
    body.push('<w:p><w:r><w:drawing><wp:inline><wp:extent cx="'+cx+'" cy="'+cy+'"/><wp:docPr id="'+id+'" name="Bild '+id+'"/><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="'+id+'" name="Bild '+id+'"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rId'+id+'"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="'+cx+'" cy="'+cy+'"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')
  }}finally{rendered.canvas.width=1}}
  if(i<pdf.numPages)body.push('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
 }
 z.file('word/_rels/document.xml.rels','<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+rels.join('')+'</Relationships>');
 z.file('word/document.xml','<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><w:body>'+body.join('')+'<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134"/></w:sectPr></w:body></w:document>');
 return z.generateAsync({type:'uint8array',compression:'DEFLATE'})
}
