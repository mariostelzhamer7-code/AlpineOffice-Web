/* Local multilingual OCR. Documents and recognition stay on the device. */
import {loadScript,renderPageImage} from './pdf-tools-0192.js';
const base=new URL('./pdf-tools/',import.meta.url);
export const languages=[['auto','Automatisch (5 Sprachen)'],['deu','Deutsch'],['eng','Englisch'],['ron','Rumänisch'],['pol','Polnisch'],['ukr','Ukrainisch'],['deu+eng','Deutsch + Englisch']];
const autoLanguages='ron+deu+eng+pol+ukr';
async function createWorker(lang,progress){
 if(!languages.some(([l])=>l===lang))throw Error('Nicht unterstützte OCR-Sprache.');
 await loadScript('pdf-tools/tesseract.min.js');
 return globalThis.Tesseract.createWorker(lang==='auto'?autoLanguages:lang,1,{workerPath:new URL('worker.min.js',base).href,corePath:new URL('core/',base).href,langPath:new URL('lang/',base).href,workerBlobURL:false,logger:m=>progress?.(m.status,m.progress||0)});
}
function wordsFrom(data){
 const words=data.words?.length?data.words:(data.blocks||[]).flatMap(b=>(b.paragraphs||[]).flatMap(p=>(p.lines||[]).flatMap(l=>l.words||[])));
 return words.filter(w=>w.text?.trim()&&w.bbox&&w.bbox.x1>w.bbox.x0&&w.bbox.y1>w.bbox.y0);
}
// Align repeated cell starts over consecutive rows, avoiding ordinary paragraph lines.
export function detectTables(words){
 const all=words.filter(w=>w.text?.trim()&&w.bbox).map(w=>({...w,x:w.bbox.x0,y:(w.bbox.y0+w.bbox.y1)/2,h:w.bbox.y1-w.bbox.y0})).filter(w=>w.h>0);
 if(!all.length)return [];
 const heights=all.map(w=>w.h).sort((a,b)=>a-b),h=heights[Math.floor(heights.length/2)],lines=[];
 for(const w of all.sort((a,b)=>a.y-b.y||a.x-b.x)){let r=lines.at(-1);if(!r||Math.abs(r.y-w.y)>Math.max(4,h*.58)){r={y:w.y,words:[]};lines.push(r)}r.words.push(w)}
 const rows=lines.map(r=>{const cells=[];let end=-Infinity;for(const w of r.words.sort((a,b)=>a.x-b.x)){if(w.x-end>h*1.35||!cells.length)cells.push({x:w.x,text:w.text});else cells.at(-1).text+=' '+w.text;end=Math.max(end,w.bbox.x1)}return {y:r.y,cells}});
 const tables=[];let pending=[];
 const flush=()=>{if(pending.length>=3){
  const anchors=[];for(const r of pending)for(const c of r.cells){let a=anchors.find(a=>Math.abs(a.x-c.x)<h*.85);if(!a){a={x:c.x,n:0};anchors.push(a)}a.n++}
  const cols=anchors.filter(a=>a.n>=Math.ceil(pending.length*.65)).sort((a,b)=>a.x-b.x);
  if(cols.length>=2&&cols.length<=24){
   const grid=pending.map(r=>{const result=cols.map(()=> '');for(const c of r.cells){let i=0;for(let j=1;j<cols.length;j++)if(Math.abs(cols[j].x-c.x)<Math.abs(cols[i].x-c.x))i=j;if(Math.abs(cols[i].x-c.x)<=h*1.4)result[i]+=(result[i]?' ':'')+c.text;else return null}return result});
   if(grid.every(Boolean)&&grid.filter(r=>r.filter(Boolean).length>=2).length>=3)tables.push(grid);
  }
 }pending=[]};
 for(const r of rows){if(r.cells.length<2||r.cells.length>24){flush();continue}if(pending.length&&r.y-pending.at(-1).y>h*4)flush();pending.push(r)}flush();return tables;
}
async function recognize(worker,r){const v=await worker.recognize(r.canvas,{}, {text:true,blocks:true}),words=wordsFrom(v.data);return {...r,text:v.data.text||'',words,confidence:Math.round(v.data.confidence||0),tables:detectTables(words)}}
export async function ocrPage(pdf,i,lang,progress){
 const worker=await createWorker(lang,progress);
 try{const r=await renderPageImage(pdf,i,3,10e6);try{return await recognize(worker,r)}catch(e){r.canvas.width=1;throw e}}finally{await worker.terminate()}
}
let fontBytes;
async function unicodeFont(doc){
 const {default:fontkit}=await import('./pdf-tools/fontkit-0200.js');doc.registerFontkit(fontkit);
 if(!fontBytes)fontBytes=fetch(new URL('DejaVuSans.ttf',base)).then(r=>{if(!r.ok)throw Error('Lokale OCR-Schrift fehlt.');return r.arrayBuffer()}).catch(e=>{fontBytes=null;throw e});
 return doc.embedFont(await fontBytes,{subset:true});
}
async function addPage(doc,lib,font,result,text){
 const p=doc.addPage([result.width,result.height]),img=await doc.embedJpg(result.canvas.toDataURL('image/jpeg',.95));p.drawImage(img,{x:0,y:0,width:result.width,height:result.height});
 const allowed=new Set(font.getCharacterSet()),clean=s=>Array.from(s.normalize('NFC')).filter(c=>allowed.has(c.codePointAt(0))).join('');
 if(text===result.text&&result.words.length){
 for(const w of result.words){const b=w.bbox,t=clean(w.text);if(!t)continue;
 const x=b.x0/result.canvas.width*result.width,y=result.height-b.y1/result.canvas.height*result.height,ww=(b.x1-b.x0)/result.canvas.width*result.width,h=(b.y1-b.y0)/result.canvas.height*result.height;
 const size=Math.max(1,Math.min(h,ww/Math.max(.01,font.widthOfTextAtSize(t,1))));p.drawText(t,{x,y,size,font,opacity:0})}
 }else{
 // Manually corrected text is searchable, but no longer aligned to individual scan words.
 const lines=text.split('\n').map(clean).filter(Boolean);for(let i=0;i<lines.length;i++){const t=lines[i],size=Math.max(.5,Math.min(10,(result.width-12)/Math.max(.01,font.widthOfTextAtSize(t,1)),(result.height-12)/Math.max(1,lines.length)*.8));p.drawText(t,{x:6,y:Math.max(2,result.height-6-size*(i+1)),size,font,opacity:0})}
 }
}
export async function ocrPdf(lib,result,text){const doc=await lib.PDFDocument.create(),font=await unicodeFont(doc);await addPage(doc,lib,font,result,text);return doc.save()}
export async function ocrPages(pdf,lib,ids,lang,progress){
 const worker=await createWorker(lang,(s,p)=>progress?.('OCR '+s,Math.round(p*100))),out=await lib.PDFDocument.create(),texts=[],tables=[],confidence=[];
 try{const font=await unicodeFont(out);for(let k=0;k<ids.length;k++){const i=ids[k]+1;progress?.('Seite '+i+' ('+(k+1)+'/'+ids.length+')',0);
 const r=await renderPageImage(pdf,i,3,10e6);try{const result=await recognize(worker,r);texts.push('Seite '+i+'\n'+result.text);tables.push(...result.tables.map(rows=>({page:i,rows})));confidence.push(result.confidence);await addPage(out,lib,font,result,result.text)}finally{r.canvas.width=1;r.canvas.height=1}
 }}finally{await worker.terminate()}
 return {bytes:await out.save(),text:texts.join('\n\n\f\n\n'),tables,confidence:Math.round(confidence.reduce((a,b)=>a+b,0)/Math.max(1,confidence.length))};
}
export async function tableExport(tables){
 if(!tables.length)throw Error('Keine ausreichend regelmäßig angeordneten Tabellen erkannt.');
 // xlsxExport saves strings as literal cells (including strings beginning with =).
 const xl=await import('./xlsx-CxqyHnLP.js'),book=xl.utils.book_new();tables.forEach((t,i)=>xl.utils.book_append_sheet(book,xl.utils.aoa_to_sheet(t.rows),('S'+(t.page||1)+' Tabelle '+(i+1)).slice(0,31)));return xl.writeXLSX(book,{type:'array',compression:true});
}
