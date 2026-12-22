/* Redaction by reconstruction. No original PDF objects or original text layer are copied. */
import {renderPageImage} from './pdf-tools-0192.js';
import {ocrPages} from './pdf-ocr-0200.js';
export async function redactPdf(pdf,lib,pdfjs,masks,{searchable=true,lang='deu',progress}={}){
 if(!Array.isArray(masks)||!masks.length||masks.some(m=>!Number.isInteger(m.page)||m.page<1||m.page>pdf.numPages||![m.x,m.y,m.w,m.h].every(Number.isFinite)||m.w<=0||m.h<=0))throw Error('Ungültiger Schwärzungsbereich.');
 const out=await lib.PDFDocument.create({updateMetadata:false});out.setTitle('Geschwärzte Kopie');out.setCreator('AlpineOffice');out.setProducer('AlpineOffice');
 let painted=0;
 for(let i=1;i<=pdf.numPages;i++){
  progress?.('Schwärzung: Seite '+i+' / '+pdf.numPages,0);
  const {canvas,viewport,width,height}=await renderPageImage(pdf,i,3,10e6);
  try{
   const c=canvas.getContext('2d');c.fillStyle='#000';c.globalAlpha=1;c.globalCompositeOperation='source-over';
   for(const mask of masks.filter(m=>m.page===i)){
    const corners=[[mask.x,mask.y],[mask.x+mask.w,mask.y],[mask.x,mask.y+mask.h],[mask.x+mask.w,mask.y+mask.h]].map(a=>viewport.convertToViewportPoint(...a));
    const xs=corners.map(v=>v[0]),ys=corners.map(v=>v[1]),pad=Math.ceil(2*viewport.scale);
    const x0=Math.max(0,Math.floor(Math.min(...xs))-pad),y0=Math.max(0,Math.floor(Math.min(...ys))-pad),x1=Math.min(canvas.width,Math.ceil(Math.max(...xs))+pad),y1=Math.min(canvas.height,Math.ceil(Math.max(...ys))+pad);
    if(x1<=x0||y1<=y0)throw Error('Schwärzungsbereich auf Seite '+i+' liegt außerhalb des sichtbaren Bereichs.');
    c.fillRect(x0,y0,x1-x0,y1-y0);painted++;
   }
   const img=await out.embedPng(canvas.toDataURL('image/png')),p=out.addPage([width,height]);p.drawImage(img,{x:0,y:0,width,height});
  }finally{canvas.width=1;canvas.height=1}
 }
 if(painted!==masks.length)throw Error('Nicht alle Schwärzungsbereiche wurden verarbeitet.');
 const clean=await out.save({useObjectStreams:false});
 if(!searchable)return {bytes:clean,confidence:null,painted};
 // OCR is deliberately run on the sanitized image-only document, never on the original.
 const raster=await pdfjs.getDocument({data:clean.slice(),isEvalSupported:false,useSystemFonts:true}).promise;
 try{const result=await ocrPages(raster,lib,Array.from({length:raster.numPages},(_,i)=>i),lang,progress);return {bytes:result.bytes,confidence:result.confidence,painted}}
 finally{await raster.destroy()}
}
