import {embeddedTextSource,wrapMeasured} from "./pdf-edit-0196.js";
import {renderPageImage,alignedRows,esc} from './pdf-tools-0192.js';
export async function visualCompare(a,b,progress){
 const results=[];for(let i=1;i<=Math.max(a.numPages,b.numPages);i++){
  progress?.(i);if(i>a.numPages||i>b.numPages){results.push({page:i,missing:true});continue}
  const x=await renderPageImage(a,i,1.2,2e6),y=await renderPageImage(b,i,1.2,2e6);
  try{const w=Math.max(x.canvas.width,y.canvas.width),h=Math.max(x.canvas.height,y.canvas.height),c=document.createElement('canvas'),d=document.createElement('canvas');c.width=d.width=w;c.height=d.height=h;const cx=c.getContext('2d',{alpha:false}),dx=d.getContext('2d',{alpha:false});cx.fillStyle=dx.fillStyle='#fff';cx.fillRect(0,0,w,h);dx.fillRect(0,0,w,h);cx.drawImage(x.canvas,0,0);dx.drawImage(y.canvas,0,0);const aa=cx.getImageData(0,0,w,h),bb=dx.getImageData(0,0,w,h);let changed=0;
   for(let j=0;j<aa.data.length;j+=4){const delta=Math.max(Math.abs(aa.data[j]-bb.data[j]),Math.abs(aa.data[j+1]-bb.data[j+1]),Math.abs(aa.data[j+2]-bb.data[j+2]));if(delta>24){changed++;aa.data[j]=230;aa.data[j+1]=35;aa.data[j+2]=60}else{const gray=(aa.data[j]+aa.data[j+1]+aa.data[j+2])/3;aa.data[j]=aa.data[j+1]=aa.data[j+2]=gray*.5+128}}
   if(changed||x.width!==y.width||x.height!==y.height){cx.putImageData(aa,0,0);results.push({page:i,percent:(changed/(w*h)*100),differentSize:x.width!==y.width||x.height!==y.height,preview:results.length<20?c.toDataURL('image/jpeg',.72):null})}c.width=d.width=1;
  }finally{x.canvas.width=y.canvas.width=1}
 }return results
}
export function addBookmark(doc,lib,title,pageIndex){
 const N=lib.PDFName.of,ctx=doc.context,root=doc.catalog;let outline=root.lookupMaybe(N('Outlines'),lib.PDFDict),outlineRef=root.get(N('Outlines'));
 if(!outline){outline=ctx.obj({Type:N('Outlines'),Count:0});outlineRef=ctx.register(outline);root.set(N('Outlines'),outlineRef)}else if(!(outlineRef instanceof lib.PDFRef)){outlineRef=ctx.register(outline);root.set(N('Outlines'),outlineRef)}
 const last=outline.get(N('Last')),first=outline.get(N('First'));if(last&&!(last instanceof lib.PDFRef))throw Error('Diese komplexe Lesezeichenstruktur wird nicht verändert.');
 const item=ctx.obj({Title:lib.PDFHexString.fromText(title),Parent:outlineRef,Dest:[doc.getPage(pageIndex).ref,N('Fit')]}),ref=ctx.register(item);
 if(last){ctx.lookup(last,lib.PDFDict).set(N('Next'),ref);item.set(N('Prev'),last)}else outline.set(N('First'),ref);
 outline.set(N('Last'),ref);const count=outline.lookupMaybe(N('Count'),lib.PDFNumber)?.asNumber()||0;outline.set(N('Count'),lib.PDFNumber.of(Math.max(0,count)+1))
}
export async function excelStructured(pdf){
 const l=await import('./xlsx-CxqyHnLP.js'),book=l.utils.book_new(),rows=await alignedRows(pdf);
 const number=v=>{const s=v.trim();if(/^-?\d+([.,]\d{1,2})?$/.test(s)&&!/^0\d/.test(s)&&s.length<16){const n=Number(s.replace(',','.'));if(Number.isFinite(n))return n}return v};
 rows.forEach((r,i)=>{const a=r.map(row=>row.map(number)),sheet=l.utils.aoa_to_sheet(a.length?a:[['Keine Textebene']]);sheet['!cols']=Array.from({length:Math.max(1,...r.map(x=>x.length))},(_,j)=>({wch:Math.min(60,Math.max(12,...r.map(row=>String(row[j]||'').length+2)))}));l.utils.book_append_sheet(book,sheet,'Seite '+(i+1))});return l.writeXLSX(book,{type:'array',compression:true})
}
// Reflow a selected run of consecutive aligned text objects. Does not move other objects.
export async function paragraphReplace(doc,p,lib,objects,text,width,allObjects=[]){
 if(objects.length<2||objects.some(o=>o.kind!=='text'||o.fontFallback!==objects[0].fontFallback||(o.fontFallback?o.fontRef!==objects[0].fontRef||JSON.stringify(o.spacing)!==JSON.stringify(objects[0].spacing):o.font!==objects[0].font)||o.size!==objects[0].size||o.color!==objects[0].color||Math.abs(o.x-objects[0].x)>8||o.tm.slice(0,4).some((n,i)=>Math.abs(n-[1,0,0,1][i])>.001)||o.parent.some((n,i)=>Math.abs(n-[1,0,0,1,0,0][i])>.001)))throw Error('Nur gleich formatierte, waagerechte Textzeilen können zusammen umbrochen werden.');
 const sorted=[...objects].sort((a,b)=>b.y-a.y),first=sorted[0];if(!Number.isFinite(width)||width<20||first.x+width>p.getWidth()||first.x<0||sorted.some((o,i)=>o.text.includes('\n')||(i>0&&(sorted[i-1].y-o.y<first.size*.7||sorted[i-1].y-o.y>first.size*1.9))))throw Error('Bitte benachbarte Zeilen innerhalb der Seite auswählen.');const selected=new Set(sorted.map(o=>o.ref+':'+o.start)),bottom=sorted.at(-1).y;
 for(const other of allObjects){if(selected.has(other.ref+':'+other.start)||other.kind!=='text')continue;if(other.y>=bottom-first.size*.35&&other.y<=first.y+first.size*.35&&other.x>=first.x-1&&other.x<first.x+width)throw Error('Im ausgewählten Absatzbereich befinden sich weitere Textobjekte. Bitte Breite reduzieren oder zusammengehörige Zeilen auswählen.')}
 const size=first.size,step=(first.y-sorted.at(-1).y)/(sorted.length-1);
 let originalSource=null,rows=[];
 if(first.fontFallback){originalSource=embeddedTextSource(doc,p,lib,{...first,step},{text,font:first.font,size,x:first.x,y:first.y,color:first.color,wrap:true,wrapWidth:width,maxLines:sorted.length})}
 else{const font=await doc.embedFont(first.font);rows=wrapMeasured(String(text),t=>font.widthOfTextAtSize(t,size),width);
 if(rows.length>sorted.length)throw Error('Der neue Absatz benötigt mehr Zeilen als der ausgewählte Bereich. Bitte breiter machen oder weniger Text eingeben.');
}
 const N=lib.PDFName.of,ctx=doc.context,contents=ctx.lookup(p.node.get(N('Contents'))),refs=contents instanceof lib.PDFArray?Array.from({length:contents.size()},(_,i)=>contents.get(i)):[p.node.get(N('Contents'))],changes=new Map();
 for(const o of sorted){if(!changes.has(o.ref))changes.set(o.ref,[]);changes.get(o.ref).push(o)}
 for(const [ref,objs] of changes){const i=refs.findIndex(r=>String(r)===ref),raw=ctx.lookup(refs[i]),decoded=lib.decodePDFRawStream(raw).decode();let src='';for(let j=0;j<decoded.length;j+=8192)src+=String.fromCharCode(...decoded.subarray(j,j+8192));for(const o of objs.sort((a,b)=>b.start-a.start)){if(src.slice(o.start,o.end)!==o.original)throw Error('PDF-Inhalt wurde inzwischen geändert.');src=src.slice(0,o.start)+(o.empty||'')+src.slice(o.end)}refs[i]=ctx.register(ctx.flateStream(Uint8Array.from(src,c=>c.charCodeAt(0))))}
 p.node.set(N('Contents'),ctx.obj(refs));if(originalSource){p.node.addContentStream(ctx.register(ctx.flateStream(Uint8Array.from(originalSource,c=>c.charCodeAt(0)))))}else{const c=first.color,font=await doc.embedFont(first.font);p.drawText(rows.join('\n'),{x:first.x,y:first.y,size,font,lineHeight:step,color:lib.rgb(...[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)/255))})}
}
