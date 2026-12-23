import {parseVector,vectorSource} from "./pdf-graphics-0196.js";
/* Native editing of isolated, simple content objects. No rasterization or cover-up. */
const N='[-+]?(?:\\d+(?:\\.\\d*)?|\\.\\d+)';
const number= new RegExp('^'+N+'$');
const num=v=>{const n=Number(v);if(!Number.isFinite(n))throw Error('Ungültiger Zahlenwert.');return n};
const hexColor=(v,l)=>l.rgb(...[1,3,5].map(i=>parseInt(v.slice(i,i+2),16)/255));
const rgbHex=vals=>'#'+vals.map(v=>Math.round(Math.max(0,Math.min(1,v))*255).toString(16).padStart(2,'0')).join('');
const fmt=n=>String(Math.round(n*1e5)/1e5);
const matrix=(a,b)=>[a[0]*b[0]+a[2]*b[1],a[1]*b[0]+a[3]*b[1],a[0]*b[2]+a[2]*b[3],a[1]*b[2]+a[3]*b[3],a[0]*b[4]+a[2]*b[5]+a[4],a[1]*b[4]+a[3]*b[5]+a[5]];
const builtin=['Helvetica','Helvetica-Bold','Helvetica-Oblique','Helvetica-BoldOblique','Times-Roman','Times-Bold','Times-Italic','Times-BoldItalic','Courier','Courier-Bold','Courier-Oblique','Courier-BoldOblique'];
// Effective page dimensions include BOTH PDF transformations, never the raw Tf alone.
export function textScale(o){const m=matrix(o.parent||[1,0,0,1,0,0],o.tm||[1,0,0,1,0,0]);return {x:Math.hypot(m[0],m[1]),y:Math.hypot(m[2],m[3])}}
export function effectiveTextSize(o){return o.size*textScale(o).y}
function checkedSize(o,size){const pt=size*textScale(o).y;if(!Number.isFinite(pt)||pt<.1||pt>300||size<=0||size>1e6)throw Error('Ungültige effektive Schriftgröße.');return size}
export const pdfFontChoices=builtin;
function tokens(s){
 const out=[];let i=0;
 while(i<s.length){const c=s[i];if(/\s/.test(c)||c==='\0'){i++;continue}if(c==='%'){while(i<s.length&&!/[\r\n]/.test(s[i]))i++;continue}const start=i;
 if(c==='('){let depth=1;i++;while(i<s.length&&depth){if(s[i]==='\\'){i+=2;continue}if(s[i]==='(')depth++;if(s[i]===')')depth--;i++}if(depth)return null}
 else if(c==='<'&&s[i+1]!=='<'){i=s.indexOf('>',i+1);if(i<0)return null;i++}
 else if(s.slice(i,i+2)==='<<'||s.slice(i,i+2)==='>>')i+=2;
 else if('[]{}<>'.includes(c))i++;
 else {if(c==='/')i++;while(i<s.length&&!/[\s\0()[\]{}<>/%]/.test(s[i]))i++;if(i===start)i++}
 const t=s.slice(start,i);if(t==='BI'||t==='ID'||t==='EI')return null;out.push({t,start,end:i});
 }
 return out;
}
const identity=[1,0,0,1,0,0];
const near=(a,b,tol=1e-5)=>Math.abs(a-b)<tol;
const point=(m,x,y)=>[m[0]*x+m[2]*y+m[4],m[1]*x+m[3]*y+m[5]];
function inverse(m){const d=m[0]*m[3]-m[1]*m[2];if(Math.abs(d)<1e-8)throw Error('Nicht invertierbare Grafiktransformation.');return [m[3]/d,-m[1]/d,-m[2]/d,m[0]/d,(m[2]*m[5]-m[3]*m[4])/d,(m[1]*m[4]-m[0]*m[5])/d]}
function decodeString(s){
 if(s[0]==='<'){let h=s.slice(1,-1).replace(/\s/g,'');if(!/^[a-f0-9]*$/i.test(h))return null;if(h.length%2)h+='0';return new TextDecoder('windows-1252').decode(Uint8Array.from(h.match(/../g)||[],v=>parseInt(v,16)))}
 if(s[0]==='('){let v=s.slice(1,-1),out=[];for(let i=0;i<v.length;i++){let c=v[i];if(c!=='\\'){out.push(c.charCodeAt(0)&255);continue}c=v[++i];if(c==='\r'){if(v[i+1]==='\n')i++;continue}if(c==='\n')continue;if(/[0-7]/.test(c||'')){let o=c;while(o.length<3&&/[0-7]/.test(v[i+1]||''))o+=v[++i];out.push(parseInt(o,8)&255);continue}out.push(({n:10,r:13,t:9,b:8,f:12})[c]??(c||'').charCodeAt(0))}return new TextDecoder('windows-1252').decode(Uint8Array.from(out))}return null
}
const winAnsi=new Map();for(let i=32;i<256;i++){const ch=new TextDecoder('windows-1252').decode(Uint8Array.of(i));if(!/[\u0000-\u001f\u007f-\u009f\ufffd]/.test(ch))winAnsi.set(ch,i.toString(16).padStart(2,'0'))}const winAnsiCode=ch=>winAnsi.get(ch);
function positionedRuns(ts,resources,lib,parent,items,baseColor,state={}){
 let font=state.font||null,size=state.size||0,color=baseColor.slice(),colorOp=state.colorOp||null,tm=identity.slice(),line=identity.slice(),leading=state.leading||0,sp={tc:0,tw:0,tz:100,...state.spacing},positioned=false,results=[];
 if(state.tr||state.ts)return [];
 const t=ts.map(x=>x.t),numbers=(i,n)=>t.slice(i,i+n).length===n&&t.slice(i,i+n).every(x=>number.test(x));
 const move=(x,y)=>{line=matrix(line,[1,0,0,1,x,y]);tm=line.slice();positioned=true};
 for(let i=1;i<t.length-1;){let n=0;if(t[i].startsWith('/')&&number.test(t[i+1])&&t[i+2]==='Tf'){font=t[i];size=+t[i+1];i+=3;continue}
 if(numbers(i,3)&&t[i+3]==='rg'){color=t.slice(i,i+3).map(Number);colorOp=t.slice(i,i+4).join(' ');i+=4;continue}
 if(numbers(i,1)&&t[i+1]==='g'){color=Array(3).fill(+t[i]);colorOp=t.slice(i,i+2).join(' ');i+=2;continue}
 if(numbers(i,4)&&t[i+4]==='k'){const [c,m,y,k]=t.slice(i,i+4).map(Number);color=[1-Math.min(1,c+k),1-Math.min(1,m+k),1-Math.min(1,y+k)];colorOp=t.slice(i,i+5).join(' ');i+=5;continue}
 if(numbers(i,1)&&['Tc','Tw','Tz'].includes(t[i+1])){sp[t[i+1].toLowerCase()]=+t[i];i+=2;continue}
 if(numbers(i,1)&&['Tr','Ts'].includes(t[i+1])&&+t[i]===0){i+=2;continue}
 if(numbers(i,1)&&t[i+1]==='TL'){leading=+t[i];i+=2;continue}
 if(numbers(i,6)&&t[i+6]==='Tm'){tm=t.slice(i,i+6).map(Number);line=tm.slice();positioned=true;i+=7;continue}
 if(numbers(i,2)&&['Td','TD'].includes(t[i+2])){if(t[i+2]==='TD')leading=-Number(t[i+1]);move(+t[i],+t[i+1]);i+=3;continue}
 if(t[i]==='T*'){move(0,-leading);i++;continue}
 // Several consecutive show commands form one line, e.g. a name split into
 // kerning fragments by an ERP PDF generator. Preserve the whole source span.
 const showAt=j=>{if((t[j]?.startsWith('<')||t[j]?.startsWith('('))&&t[j+1]==='Tj')return {n:2,parts:[t[j]]};if(t[j]==='['){const end=t.indexOf(']',j+1);if(end>j&&t[end+1]==='TJ'&&t.slice(j+1,end).every(v=>number.test(v)||v.startsWith('<')||v.startsWith('(')))return {n:end+2-j,parts:t.slice(j+1,end)}}return null};
 let first=showAt(i),preShow='',headShow=null;
 if(!first&&(t[i]?.startsWith('<')||t[i]?.startsWith('('))&&t[i+1]==="'"){move(0,-leading);first={n:2,parts:[t[i]]};preShow='T*';headShow=t[i]+' Tj'}
 if(!first&&numbers(i,2)&&(t[i+2]?.startsWith('<')||t[i+2]?.startsWith('('))&&t[i+3]==='"'){sp.tw=+t[i];sp.tc=+t[i+1];move(0,-leading);first={n:4,parts:[t[i+2]]};preShow=t[i]+' Tw '+t[i+1]+' Tc T*';headShow=t[i+2]+' Tj'}
 if(!first||!font||!size||!positioned)return [];let parts=first.parts.slice();n=first.n;let more;while((more=showAt(i+n))){parts.push(...more.parts);n+=more.n}
 const showOriginal=headShow?headShow+' '+t.slice(i+first.n,i+n).join(' '):null;
 const synthetic=['BT',...color.map(String),'rg',font,String(size),'Tf',String(sp.tc),'Tc',String(sp.tw),'Tw',String(sp.tz),'Tz',...tm.map(String),'Tm','[',...parts,']','TJ','ET'];
 const obj=parseText(synthetic,resources,lib,parent,items,baseColor);if(obj)results.push({...obj,colorOp,preShow,showOriginal,nativeRun:true,start:ts[i].start,end:ts[i+n-1].end});positioned=false;i+=n

 }return results
}
function parseText(t,resources,lib,parent,items,baseColor=[0,0,0],state={}){
 if(t[0]!=='BT'||t.at(-1)!=='ET')return null;
 let font=state.font,sz=state.size,tm=identity.slice(),line=identity.slice(),leading=state.leading||0,color=baseColor.slice(),spacing={tc:0,tw:0,tz:100,...state.spacing},seen=false,shown=[],empty=[],i=1;
 if(state.tr||state.ts)return null;
 const numbers=(n)=>t.slice(i,i+n).length===n&&t.slice(i,i+n).every(v=>number.test(v));
 const move=(x,y)=>{line=matrix(line,[1,0,0,1,x,y]);tm=line.slice()};
 while(i<t.length-1){
  if(t[i]==='T*'){move(0,-leading);empty.push('T*');i++;continue}
  if(numbers(3)&&t[i+3]==='rg'&&!seen){color=t.slice(i,i+3).map(Number);empty.push(...t.slice(i,i+4));i+=4;continue}
  if(numbers(1)&&t[i+1]==='g'&&!seen){color=Array(3).fill(+t[i]);empty.push(...t.slice(i,i+2));i+=2;continue}
  if(numbers(4)&&t[i+4]==='k'&&!seen){const [c,m,y,k]=t.slice(i,i+4).map(Number);color=[1-Math.min(1,c+k),1-Math.min(1,m+k),1-Math.min(1,y+k)];empty.push(...t.slice(i,i+5));i+=5;continue}
  if(t[i].startsWith('/')&&numbers(0)&&number.test(t[i+1])&&t[i+2]==='Tf'&&!seen){font=t[i];sz=+t[i+1];empty.push(...t.slice(i,i+3));i+=3;continue}
  if(numbers(1)&&['Tc','Tw','Tz'].includes(t[i+1])&&!seen){spacing[t[i+1].toLowerCase()]=+t[i];empty.push(...t.slice(i,i+2));i+=2;continue}
  if(numbers(1)&&['Tr','Ts'].includes(t[i+1])&&!seen&&+t[i]===0){empty.push(...t.slice(i,i+2));i+=2;continue}
  if(numbers(1)&&t[i+1]==='TL'){leading=+t[i];empty.push(...t.slice(i,i+2));i+=2;continue}
  if(numbers(6)&&t[i+6]==='Tm'){tm=t.slice(i,i+6).map(Number);line=tm.slice();empty.push(...t.slice(i,i+7));i+=7;continue}
  if(numbers(2)&&['Td','TD'].includes(t[i+2])){if(t[i+2]==='TD')leading=-Number(t[i+1]);move(+t[i],+t[i+1]);empty.push(...t.slice(i,i+3));i+=3;continue}
  let str=null,rawGlyph=null;
  if((t[i].startsWith('<')||t[i].startsWith('('))&&t[i+1]==='Tj'){str=decodeString(t[i]);rawGlyph=t[i];empty.push('<>','Tj');i+=2}
  else if(t[i]==='['){const values=[],parts=[];let j=i+1;while(j<t.length-1&&t[j]!==']'){const v=t[j++];if(v.startsWith('<')||v.startsWith('(')){const dec=decodeString(v);if(dec===null)return null;values.push(dec);parts.push(v)}else if(number.test(v)){if(+v < -200)values.push(' ')}else return null}if(t[j]!==']'||t[j+1]!=='TJ')return null;str=values.join('');if(parts.every(x=>/^<[0-9a-f\s]+>$/i.test(x)))rawGlyph='<'+parts.map(x=>x.slice(1,-1).replace(/\s/g,'')).join('')+'>';empty.push('[]','TJ');i=j+2}
  else return null;
  if(str===null||!font||!sz)return null;if(str.length){shown.push({str,tm:tm.slice(),rawGlyph});seen=true}
 }
 if(!shown.length||!font||sz<=0)return null;
 const fonts=resources.lookupMaybe(lib.PDFName.of('Font'),lib.PDFDict),d=fonts?.lookupMaybe(lib.PDFName.of(font.slice(1)),lib.PDFDict);if(!d)return null;
 const subtype=d.get(lib.PDFName.of('Subtype'))?.toString(),base=d.get(lib.PDFName.of('BaseFont'))?.toString().slice(1),encoding=d.get(lib.PDFName.of('Encoding'))?.toString();
 const fref=fonts.get(lib.PDFName.of(font.slice(1))),fontRef=fref instanceof lib.PDFRef?String(fref):'direct:'+font;const standard=subtype==='/Type1'&&builtin.includes(base)&&encoding==='/WinAnsiEncoding',simple=['/Type1','/TrueType'].includes(subtype)&&encoding==='/WinAnsiEncoding';const first=shown[0].tm;
 if(Math.abs(first[0]*first[3]-first[1]*first[2])<1e-8)return null;
 // Only one run or regularly spaced, parallel lines. Do not silently flatten mixed formatting.
 let step=sz*1.25;
 if(shown.length>1){const inv=inverse(first);const dist=point(inv,shown[1].tm[4],shown[1].tm[5]);step=-dist[1];if(step<=0||Math.abs(dist[0])>.01)return null;for(let k=1;k<shown.length;k++){const a=shown[k].tm,v=point(inv,a[4],a[5]);if(a.slice(0,4).some((n,j)=>!near(n,first[j]))||Math.abs(v[0])>.01||Math.abs(v[1]+step*k)>.05)return null}}
 const lines=[];const glyphMap={};let nativeWidth=0;for(const run of shown){if(standard){if(run.str.includes('\ufffd'))return null;lines.push(run.str)}else{
   // For embedded/subset fonts use the renderer's Unicode mapping only when a unique
   // text item has the same baseline origin. Otherwise decline rather than corrupt.
   const pos=point(parent,run.tm[4],run.tm[5]),candidates=(items||[]).filter(v=>v.str?.trim()&&v.transform&&Math.hypot(v.transform[4]-pos[0],v.transform[5]-pos[1])<.6);
   if(candidates.length!==1)return null;const item=candidates[0];lines.push(item.str);nativeWidth=Math.max(nativeWidth,item.width||0);
   if(simple&&run.rawGlyph){const raw=decodeString(run.rawGlyph),mapped=Array.from(item.str);if(raw&&Array.from(raw).length===mapped.length){for(const [i,ch] of Array.from(raw).entries()){const code=winAnsiCode(ch);if(code&&mapped[i]===ch)glyphMap[ch]=code}}}
   if(subtype==='/Type0'&&encoding==='/Identity-H'&&run.rawGlyph?.startsWith('<')){
    const codes=run.rawGlyph.slice(1,-1).replace(/\s/g,'').match(/.{4}/g)||[],chars=Array.from(item.str);
    if(codes.length===chars.length&&codes.join('').length===run.rawGlyph.slice(1,-1).replace(/\s/g,'').length){
     for(let j=0;j<chars.length;j++){const c=chars[j],v=codes[j];if(glyphMap[c]&&glyphMap[c]!==v)glyphMap[c]=null;else if(!(c in glyphMap))glyphMap[c]=v}
    }
   }
 }}
 if(simple&&!standard&&!/^[A-Z]{6}\+/.test(base||'')&&!d.lookupMaybe(lib.PDFName.of('FontDescriptor'),lib.PDFDict)?.entries().some(([k])=>['/FontFile','/FontFile2','/FontFile3'].includes(String(k))))for(const [ch,code] of winAnsi)glyphMap[ch]=code;
 const [x,y]=point(parent,first[4],first[5]);
 return {kind:'text',text:lines.join('\n'),x,y,size:sz,font:standard?base:'Helvetica',originalFont:base||font,fontFallback:!standard,simple,glyphMap,fontKey:font,nativeWidth,fontRef,spacing,color:rgbHex(color),tm:first,parent,step,empty:'BT\n'+empty.join(' ')+'\nET'}
}
function parseImage(t,resources,lib,parent){
 if(t[0]!=='q'||t.at(-1)!=='Q')return null;let m=identity.slice(),i=1,crop=[0,0,0,0];
 while(i<t.length-1&&t.slice(i,i+6).length===6&&t.slice(i,i+6).every(v=>number.test(v))&&t[i+6]==='cm'){m=matrix(m,t.slice(i,i+6).map(Number));i+=7}
 if(t.slice(i,i+7).join(' ')==='0 0 1 1 re W n'){
  i+=7;if(t.slice(i,i+6).length!==6||!t.slice(i,i+6).every(v=>number.test(v))||t[i+6]!=='cm')return null;
  const [sx,b,c,sy,tx,ty]=t.slice(i,i+6).map(Number);if(sx<1||sy<1||!near(b,0)||!near(c,0))return null;
  const left=-tx/sx,bottom=-ty/sy,right=1-1/sx-left,top=1-1/sy-bottom;if([left,top,right,bottom].some(z=>z<-.0001||z>=1))return null;crop=[left,top,right,bottom].map(v=>Math.max(0,+((v*100).toFixed(3))));i+=7
 }
 if(i!==t.length-3||!t[i].startsWith('/')||t[i+1]!=='Do')return null;
 const name=t[i],xs=resources.lookupMaybe(lib.PDFName.of('XObject'),lib.PDFDict),object=xs?.lookup(lib.PDFName.of(name.slice(1)));
 if(object?.dict?.has(lib.PDFName.of('OC'))||!object?.dict||object.dict.get(lib.PDFName.of('Subtype'))?.toString()!=='/Image')return null;
 const global=matrix(parent,m),w=Math.hypot(global[0],global[1]),h=Math.hypot(global[2],global[3]);if(w<.01||h<.01||Math.abs(global[0]*global[2]+global[1]*global[3])/(w*h)>1e-4)return null;
 return {kind:'image',name,x:global[4],y:global[5],width:w,height:h,angle:Math.atan2(global[1],global[0])*180/Math.PI,flip:global[0]*global[3]-global[1]*global[2]<0,parent,crop,pixelWidth:object.dict.lookupMaybe(lib.PDFName.of('Width'),lib.PDFNumber)?.asNumber(),pixelHeight:object.dict.lookupMaybe(lib.PDFName.of('Height'),lib.PDFNumber)?.asNumber()}
}
const binaryString=bytes=>{let s='';for(let i=0;i<bytes.length;i+=8192)s+=String.fromCharCode(...bytes.subarray(i,i+8192));return s};
const binaryBytes=s=>Uint8Array.from(s,c=>c.charCodeAt(0));
function contentStreams(doc,p,lib){const contents=p.node.get(lib.PDFName.of('Contents'));if(!contents)return [];const v=doc.context.lookup(contents);return v instanceof lib.PDFArray?Array.from({length:v.size()},(_,i)=>v.get(i)):[contents]}
export function scanNativeObjects(doc,p,lib,kind,items=[],options={}){
 const resources=p.node.Resources();if(!resources)return [];const matches=[],refs=contentStreams(doc,p,lib);
 // Track graphics state across adjacent content streams, including outer q/cm wrappers.
 let ctm=identity.slice(),stack=[],valid=true,fillColor=[0,0,0],marked=[],textState={spacing:{tc:0,tw:0,tz:100}};const hasLayers=doc.catalog.has(lib.PDFName.of("OCProperties"));
 for(let stream=0;stream<refs.length;stream++){try{const st=doc.context.lookup(refs[stream]);const data=st instanceof lib.PDFRawStream?lib.decodePDFRawStream(st).decode():st instanceof lib.PDFContentStream?st.getUnencodedContents():null;if(!data){valid=false;if(hasLayers)break;continue}if(data.length>8*1024*1024){valid=false;if(hasLayers)break;continue}const s=binaryString(data),ts=tokens(s);if(!ts){valid=false;if(hasLayers)break;continue}
 const emit=(match,a,b)=>{if(!match||!valid)return;const original=s.slice(a,b);let layer={};if(hasLayers&&marked.length){if(!options.assignLayer||marked.length!==1)return;const m=marked[0],end=ts.findIndex(t=>t.start>=b);if(!m.key||m.stream!==stream||m.next!==a||end<0||ts[end].t!=='EMC')return;layer={layerKey:m.key,wrapperStart:m.start,wrapperEnd:ts[end].end,wrapperOriginal:s.slice(m.start,ts[end].end)}}if(options.assignLayer&&(/\b(?:BDC|BMC|EMC)\b/.test(original)))return;matches.push({...match,...layer,stream,ref:String(refs[stream]),start:a,end:b,original})};
 // Our text boxes carry layout metadata in a PDF comment; the visible text remains native.
 if(kind==='text'&&!options.assignLayer&&!marked.length&&s.startsWith('% AlpineTextBox:')){const end=s.indexOf('\n'),meta=decodeBox(s.slice('% AlpineTextBox:'.length,end));if(meta){emit({...meta,kind:'textbox',parent:ctm.slice()},0,s.length);continue}}
 let operands=[];
 for(let i=0;i<ts.length;i++){const t=ts[i].t;
  if(t==='BDC'||t==='BMC'){const simple=t==='BDC'&&ts[i-2]?.t==='/OC'&&ts[i-1]?.t.startsWith('/');marked.push({key:simple?ts[i-1].t:null,start:simple?ts[i-2].start:ts[i].start,next:ts[i+1]?.start,stream});operands=[]}
  else if(t==='EMC'){if(!marked.length){valid=false;continue}marked.pop();operands=[]}
  else if(t==='q'){stack.push({ctm:ctm.slice(),fillColor:fillColor.slice(),textState:{...textState,spacing:{...textState.spacing}},start:i,stream,valid});operands=[]}
  else if(t==='Q'){const prev=stack.pop();if(!prev){valid=false;continue}if(['image','vector','graphic'].includes(kind)&&prev.stream===stream&&prev.valid){const a=prev.start,t=ts.slice(a,i+1).map(z=>z.t),obj=(kind!=='vector'?parseImage(t,resources,lib,prev.ctm):null)||(kind!=='image'?parseVector(t,prev.ctm):null);if(obj&&(!hasLayers||!t.some(v=>v==='BDC'||v==='BMC'||v==='EMC')))emit({...obj,depth:stack.length},ts[a].start,ts[i].end)}ctm=prev.ctm;fillColor=prev.fillColor;textState=prev.textState;valid=prev.valid;operands=[]}
  else if(t==='cm'){if(operands.length===6&&operands.every(v=>number.test(v)))ctm=matrix(ctm,operands.map(Number));else valid=false;operands=[]}
  else if(t==='rg'&&operands.length===3){fillColor=operands.map(Number);textState.colorOp=operands.join(' ')+' rg';operands=[]}
  else if(t==='g'&&operands.length===1){fillColor=Array(3).fill(+operands[0]);textState.colorOp=operands[0]+' g';operands=[]}
  else if(t==='k'&&operands.length===4){const [c,m,y,k]=operands.map(Number);fillColor=[1-Math.min(1,c+k),1-Math.min(1,m+k),1-Math.min(1,y+k)];textState.colorOp=operands.join(' ')+' k';operands=[]}
  else if(t==='BT'){let j=i+1;while(j<ts.length&&ts[j].t!=='ET')j++;if(j===ts.length){valid=false;break}
   const block=ts.slice(i,j+1),bt=block.map(x=>x.t);
   if(kind==='text'){const obj=parseText(bt,resources,lib,ctm,items,fillColor,textState);if(obj)emit(obj,ts[i].start,ts[j].end);else if(!options.assignLayer)for(const run of positionedRuns(block,resources,lib,ctm,items,fillColor,textState))emit(run,run.start,run.end)}
   // PDF text graphics state (font, size, spacing, leading and paint) survives ET/BT.
   // Track only actual tokens, never glyph bytes; q/Q above saves/restores the state.
   for(let k=1;k<bt.length-1;k++){const op=bt[k],v=Number(bt[k-1]);
    if(op==='Tf'&&bt[k-2]?.startsWith('/')&&Number.isFinite(v)){textState.font=bt[k-2];textState.size=v}
    else if(['Tc','Tw','Tz'].includes(op)&&Number.isFinite(v))textState.spacing[op.toLowerCase()]=v;
    else if(op==='TL'&&Number.isFinite(v))textState.leading=v;
    else if(op==='TD'&&Number.isFinite(v))textState.leading=-v;
    else if(['Tr','Ts'].includes(op)&&Number.isFinite(v))textState[op.toLowerCase()]=v;
    else if(op==='"'&&number.test(bt[k-3]||'')&&number.test(bt[k-2]||'')){textState.spacing.tw=+bt[k-3];textState.spacing.tc=+bt[k-2]}
    else if(op==='rg'&&bt.slice(k-3,k).every(x=>number.test(x))){fillColor=bt.slice(k-3,k).map(Number);textState.colorOp=bt.slice(k-3,k+1).join(' ')}
    else if(op==='g'&&Number.isFinite(v)){fillColor=Array(3).fill(v);textState.colorOp=bt.slice(k-1,k+1).join(' ')}
    else if(op==='k'&&bt.slice(k-4,k).every(x=>number.test(x))){const [c,m,y,k0]=bt.slice(k-4,k).map(Number);fillColor=[1-Math.min(1,c+k0),1-Math.min(1,m+k0),1-Math.min(1,y+k0)];textState.colorOp=bt.slice(k-4,k+1).join(' ')}
   }i=j;operands=[]}

  else if(number.test(t))operands.push(t);else operands=[];
 }
 }catch{/* unknown stream or resources; do not modify */valid=false;if(hasLayers)break}}
 if(kind==='text'){
 const maps=new Map();for(const o of matches)if(o.fontFallback&&o.fontRef){let m=maps.get(o.fontRef);if(!m){m=Object.create(null);maps.set(o.fontRef,m)}for(const [ch,code] of Object.entries(o.glyphMap||{})){if(ch in m&&m[ch]!==code)m[ch]=null;else if(!(ch in m))m[ch]=code}}
 for(const o of matches){if(o.fontFallback&&maps.has(o.fontRef))o.glyphMap=maps.get(o.fontRef)}
 }
 return matches
}
function replaceBlock(doc,p,lib,obj,newSource){
 const refs=contentStreams(doc,p,lib),index=refs.findIndex(r=>String(r)===obj.ref);if(index<0)throw Error('PDF-Inhaltsstrom nicht mehr vorhanden.');const old=doc.context.lookup(refs[index]);const s=binaryString(lib.decodePDFRawStream(old).decode());if(s.slice(obj.start,obj.end)!==obj.original)throw Error('Das PDF-Objekt wurde inzwischen verändert.');
 const next=s.slice(0,obj.start)+newSource+s.slice(obj.end);refs[index]=doc.context.register(doc.context.flateStream(binaryBytes(next)));p.node.set(lib.PDFName.of('Contents'),doc.context.obj(refs));
}
function decodeBox(encoded){try{const data=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(encoded),c=>c.charCodeAt(0))));if(typeof data.text!=='string'||data.text.length>10000||!builtin.includes(data.font)||!/^#[0-9a-f]{6}$/i.test(data.color)||!['x','y','width','height','size'].every(k=>Number.isFinite(data[k])))return null;return data}catch{return null}}
function encodeBox(o){const data=new TextEncoder().encode(JSON.stringify(o));return btoa(binaryString(data))}
function wrappedLines(text,font,size,width){return wrapMeasured(text,s=>font.widthOfTextAtSize(s,size),width)}
async function boxSource(doc,p,lib,opt){
 const o={text:String(opt.text),font:opt.font,color:opt.color,size:num(opt.size),x:num(opt.x),y:num(opt.y),width:num(opt.width),height:num(opt.height)};
 if(!builtin.includes(o.font)||o.size<1||o.size>200||o.width<8||o.height<8||o.text.length>10000)throw Error('Ungültige Textfeldgröße oder Text.');
 const font=await doc.embedFont(o.font),lines=wrappedLines(o.text,font,o.size,o.width-4),lineHeight=o.size*1.25;if(lines.length*lineHeight>o.height-2)throw Error('Der Text passt nicht in das Feld. Bitte vergrößern oder Schrift verkleinern.');
 const key=p.node.newFontDictionary(font.name,font.ref),ops=lines.map((line,i)=>lib.drawText(font.encodeText(line),{font:key,size:o.size,color:hexColor(o.color,lib),x:o.x+2,y:o.y+o.height-o.size-2-i*lineHeight,rotate:lib.degrees(0),xSkew:lib.degrees(0),ySkew:lib.degrees(0)}).map(String).join('\n')).join('\n');
 return '% AlpineTextBox:'+encodeBox(o)+'\n'+ops+'\n'
}
export async function addTextBox(doc,p,lib,opt){const source=await boxSource(doc,p,lib,opt);p.node.addContentStream(doc.context.register(doc.context.flateStream(binaryBytes(source))))}

// CID widths are specified in thousandths of the text unit. Use the actual PDF
// descendant dictionary; reject unknown encodings instead of guessing glyph widths.
function cidFontMetrics(p,lib,obj){
 const N=lib.PDFName.of,fonts=p.node.Resources()?.lookupMaybe(N('Font'),lib.PDFDict),d=fonts?.lookupMaybe(N(obj.fontKey.slice(1)),lib.PDFDict);
 if(!d||d.get(N('Subtype'))?.toString()!=='/Type0'||d.get(N('Encoding'))?.toString()!=='/Identity-H')throw Error('Diese Originalschrift kann noch nicht sicher bearbeitet werden. Bitte eine Ersatzschrift ausdrücklich auswählen.');
 const kid=d.lookupMaybe(N('DescendantFonts'),lib.PDFArray)?.lookup(0,lib.PDFDict);
 if(!kid)throw Error('Schriftinformationen fehlen.');
 const dw=kid.lookupMaybe(N('DW'),lib.PDFNumber)?.asNumber()??1000,w=kid.lookupMaybe(N('W'),lib.PDFArray),widths=new Map(),ranges=[];
 if(!Number.isFinite(dw)||dw<0||dw>10000)throw Error('Ungültige Schriftmetriken.');
 if(w){for(let i=0;i<w.size();){const first=w.lookup(i++,lib.PDFNumber).asNumber(),val=w.lookup(i++);if(val instanceof lib.PDFArray){for(let j=0;j<val.size();j++)widths.set(first+j,val.lookup(j,lib.PDFNumber).asNumber())}else if(val instanceof lib.PDFNumber){const last=val.asNumber(),width=w.lookup(i++,lib.PDFNumber).asNumber();ranges.push([first,last,width])}else throw Error('Unbekannte Schriftmetriken.');}}
 return code=>{const cid=parseInt(code,16),v=widths.get(cid)??ranges.find(([a,b])=>cid>=a&&cid<=b)?.[2]??dw;if(!Number.isFinite(v)||v<0||v>10000)throw Error('Ungültige Zeichenbreite.');return v}
}
export function wrapMeasured(text,measure,width){
 const rows=[];for(const para of text.split(/\r?\n/)){let row='';for(const part of para.split(/( +)/)){if(!part)continue;const candidate=row+part;if(measure(candidate)<=width){row=candidate;continue}if(row.trimEnd())rows.push(row.trimEnd());row='';if(!part.trim())continue;for(const c of part){if(measure(c)>width)throw Error('Ein Zeichen ist breiter als der verfügbare Textbereich.');if(row&&measure(row+c)>width){rows.push(row);row=''}row+=c}}rows.push(row.trimEnd())}return rows
}
function originalMetrics(p,lib,obj){
 if(!obj.simple)return cidFontMetrics(p,lib,obj);
 const N=lib.PDFName.of,d=p.node.Resources()?.lookupMaybe(N('Font'),lib.PDFDict)?.lookupMaybe(N(obj.fontKey.slice(1)),lib.PDFDict),first=d?.lookupMaybe(N('FirstChar'),lib.PDFNumber)?.asNumber(),widths=d?.lookupMaybe(N('Widths'),lib.PDFArray);if(!widths||!Number.isInteger(first))throw Error('Originalschrift enthält keine verwendbaren Zeichenbreiten. Bitte Ersatzschrift auswählen.');
 return code=>{const i=parseInt(code,16)-first,w=i>=0&&i<widths.size()?widths.lookupMaybe(i,lib.PDFNumber)?.asNumber():undefined;if(!Number.isFinite(w)||w<0||w>10000)throw Error('Originalschrift enthält keine Zeichenbreite für den neuen Text. Bitte Ersatzschrift auswählen.');return w}
}
export function embeddedTextSource(doc,p,lib,obj,opt){
 const text=String(opt.text),size=num(opt.size),x=num(opt.x),y=num(opt.y),tm=obj.tm||identity,parent=obj.parent||identity,scale=Math.hypot(...matrix(parent,tm).slice(0,2)),step=(obj.step||obj.size*1.25)*size/obj.size;
 if(!checkedSize(obj,size)||text.length>10000||!Number.isFinite(scale)||scale<.000001)throw Error('Ungültige Textgröße.');
 const horizontal=near(tm[1],0)&&near(tm[2],0)&&near(parent[1],0)&&near(parent[2],0)&&tm[0]>0&&tm[3]>0&&parent[0]>0&&parent[3]>0;
 const metrics=originalMetrics(p,lib,obj),g=obj.glyphMap||{},chars=Array.from(text).filter(c=>c!=='\n'&&c!=='\r'),missing=[...new Set(chars.filter(c=>!(obj.simple?/^[0-9a-f]{2}$/i.test(g[c]||''):/^[0-9a-f]{4}$/i.test(g[c]||''))))];
 if(missing.length)throw Error('Originalschrift enthält nicht alle benötigten Zeichen ('+missing.slice(0,12).join(', ')+'). Unter Textobjekte / Formatierung kannst du eine Ersatzschrift auswählen.');
 const {tc=0,tw=0,tz=100}=obj.spacing||{};if(!(tz>0&&tz<=1000))throw Error('Nicht unterstützte Zeichenskalierung.');
 const measure=s=>Array.from(s).reduce((sum,c)=>sum+metrics(g[c]||'0000')*size/1000+tc+(obj.simple&&c===' '?tw:0),0)*tz/100;
 const crop=p.getCropBox(),max=Number(opt.wrapWidth)||Math.max(20,crop.x+crop.width-x-12),lines=opt.wrap&&horizontal?wrapMeasured(text,measure,max/scale):text.split(/\r?\n/);
 if(!horizontal&&lines.length>obj.text.split('\n').length)throw Error('Umbruch bei gedrehtem Text wird noch nicht unterstützt.');
 const vertical=Math.hypot(...matrix(parent,tm).slice(2,4)),limit=Number(opt.maxLines)||Infinity;
 if(lines.length>limit||horizontal&&y-step*vertical*(lines.length-1)<crop.y+4)throw Error('Der Text passt nicht in den ausgewählten Bereich.');
 const xy=point(inverse(parent),x,y),c=hexColor(opt.color,lib),k=obj.fontKey;
 return 'q\nBT\n'+[c.red,c.green,c.blue].map(fmt).join(' ')+' rg\n'+k+' '+fmt(size)+' Tf\n'+fmt(tc)+' Tc\n'+fmt(tw)+' Tw\n'+fmt(tz)+' Tz\n'+lines.map((row,i)=>[...tm.slice(0,4),xy[0]-tm[2]*step*i,xy[1]-tm[3]*step*i].map(fmt).join(' ')+' Tm\n<'+Array.from(row,ch=>g[ch]).join('')+'> Tj').join('\n')+'\nET\nQ';
}

export async function editNativeText(doc,p,lib,obj,opt){
 if(obj.nativeRun){
  const text=String(opt.text),{x:scale,y:vertical}=textScale(obj),size=checkedSize(obj,num(opt.size)),crop=p.getCropBox(),x=num(opt.x),y=num(opt.y),max=Number(opt.wrapWidth)||Math.max(20,crop.x+crop.width-x-12),tm=obj.tm,parent=obj.parent,xy=point(inverse(parent),x,y),c=hexColor(opt.color,lib),oldc=hexColor(obj.color,lib),sp=obj.spacing||{},tc=sp.tc||0,tw=sp.tw||0,tz=sp.tz||100;
  let encode,measure,k=obj.fontKey;
  if(obj.fontFallback&&!opt.replaceFont){const g=obj.glyphMap||{},chars=Array.from(text).filter(ch=>!/[\r\n]/.test(ch)),missing=chars.filter(ch=>!g[ch]);if(missing.length)throw Error('Originalschrift enthält nicht alle benötigten Zeichen. Bitte Ersatzschrift auswählen.');const metric=originalMetrics(p,lib,obj);measure=t=>Array.from(t).reduce((a,ch)=>a+metric(g[ch])*size/1000+tc+(obj.simple&&ch===' '?tw:0),0)*tz/100;encode=t=>'<'+Array.from(t,ch=>g[ch]).join('')+'>'}
  else {if(!builtin.includes(opt.font))throw Error('Schriftart wird nicht unterstützt.');const f=await doc.embedFont(opt.font);if(opt.replaceFont||opt.font!==obj.font)k=p.node.newFontDictionary(f.name,f.ref);encode=t=>String(f.encodeText(t));measure=t=>(f.widthOfTextAtSize(t,size)+Array.from(t).length*tc+(t.match(/ /g)||[]).length*tw)*tz/100}
  const horizontal=near(tm[1],0)&&near(tm[2],0)&&near(parent[1],0)&&near(parent[2],0)&&tm[0]>0&&tm[3]>0&&parent[0]>0&&parent[3]>0,step=(obj.step||obj.size*1.25)*size/obj.size;
  const rows=opt.wrap&&horizontal?wrapMeasured(text,measure,max/scale):text.split(/\r?\n/);
  if(!horizontal&&rows.length>1||rows.length>(Number(opt.maxLines)||Infinity)||horizontal&&(x<crop.x-.01||x+max>crop.x+crop.width+1||y>crop.y+crop.height||y-step*vertical*(rows.length-1)<crop.y+2))throw Error('Der Text passt nicht in den ausgewählten Bereich.');
  if(rows.length===1&&k===obj.fontKey&&size===obj.size&&x===obj.x&&y===obj.y&&opt.color===obj.color){replaceBlock(doc,p,lib,obj,(obj.preShow?obj.preShow+'\n':'')+encode(rows[0])+' Tj');return}
  // The next original run is independently positioned. Restore line matrix, font and color, so Td/T* and following text retain their original state.
  const source=[obj.preShow||'',k+' '+fmt(size)+' Tf',(opt.color===obj.color&&obj.colorOp?obj.colorOp:[c.red,c.green,c.blue].map(fmt).join(' ')+' rg'),...rows.map((row,i)=>[...tm.slice(0,4),xy[0]-tm[2]*step*i,xy[1]-tm[3]*step*i].map(fmt).join(' ')+' Tm\n'+encode(row)+' Tj'),tm.map(fmt).join(' ')+' Tm',obj.fontKey+' '+fmt(obj.size)+' Tf',(obj.colorOp||[oldc.red,oldc.green,oldc.blue].map(fmt).join(' ')+' rg')].join('\n');
  replaceBlock(doc,p,lib,obj,source);return
 }
 if(obj.kind==='textbox'){replaceBlock(doc,p,lib,obj,await boxSource(doc,p,lib,opt));return}
 if(!builtin.includes(opt.font))throw Error('Schriftart wird nicht unterstützt.');
 const text=String(opt.text),unchangedFormat=opt.font===obj.font&&num(opt.size)===obj.size&&opt.color===obj.color&&num(opt.x)===obj.x&&num(opt.y)===obj.y;
 // The original embedded font is the default. Unknown glyphs require an explicit
 // replacement-font selection, rather than silently changing the page appearance.
 if(obj.fontFallback&&!opt.replaceFont){
  const source=embeddedTextSource(doc,p,lib,obj,{...opt,text});
  replaceBlock(doc,p,lib,obj,(obj.empty||'')+'\n'+source);return
 }
 // A single Tj run in the identical original standard font can be edited in place,
 // retaining character and word spacing, horizontal scaling, and text matrix.
 if(!obj.fontFallback&&opt.font===obj.font&&num(opt.size)===obj.size&&opt.color===obj.color&&num(opt.x)===obj.x&&num(opt.y)===obj.y&&!/[\r\n]/.test(String(opt.text))){
  const ts=tokens(obj.original)||[],shown=ts.filter(t=>['Tj','TJ'].includes(t.t));if(shown.length===1&&shown[0].t==='Tj'){const i=ts.indexOf(shown[0]),operand=ts[i-1];if(operand&&(operand.t.startsWith('(')||operand.t.startsWith('<'))){const font=await doc.embedFont(opt.font);const max=Number(opt.wrapWidth)||Math.max(20,p.getCropBox().x+p.getCropBox().width-obj.x-12);if(!opt.wrap||font.widthOfTextAtSize(String(opt.text),obj.size)*textScale(obj).x<=max){const replacement=String(font.encodeText(String(opt.text)));replaceBlock(doc,p,lib,obj,obj.original.slice(0,operand.start)+replacement+obj.original.slice(operand.end));return}}}
 }
 const font=await doc.embedFont(opt.font),k=p.node.newFontDictionary(font.name,font.ref),size=num(opt.size),x=num(opt.x),y=num(opt.y);
 checkedSize(obj,size);
 const xy=point(inverse(obj.parent||identity),x,y),tm=obj.tm||identity,step=(obj.step||size*1.25)*(size/(obj.size||size)),lines=opt.wrap?wrappedLines(String(opt.text),font,size,Math.max(1,(Number(opt.wrapWidth)||p.getCropBox().x+p.getCropBox().width-x-12)/textScale(obj).x)):String(opt.text).split(/\r?\n/),c=hexColor(opt.color,lib);
 if(lines.length>(Number(opt.maxLines)||Infinity))throw Error('Der Text passt nicht in den ausgewählten Bereich.');
 if(opt.wrap&&tm[0]===1&&tm[1]===0&&tm[2]===0&&tm[3]===1&&y-step*(lines.length-1)<p.getCropBox().y+4)throw Error('Text passt nicht auf die Seite. Bitte Breite oder Position anpassen.');
 const ops='q\nBT\n'+[c.red,c.green,c.blue].map(fmt).join(' ')+' rg\n'+k+' '+fmt(size)+' Tf\n'+lines.map((line,i)=>{const a=[...tm.slice(0,4),xy[0]-tm[2]*step*i,xy[1]-tm[3]*step*i];return a.map(fmt).join(' ')+' Tm\n'+String(font.encodeText(line))+' Tj'}).join('\n')+'\nET\nQ';
 // Retain original non-paint text-state operations for subsequent content.
 replaceBlock(doc,p,lib,obj,(obj.empty||'')+'\n'+ops);
}
// Explicitly selected, adjacent same-style lines. Descending offsets keep all
// unrelated operators intact, including mixed-format runs in the same stream.
export async function editTextGroup(doc,p,lib,objects,opt){
 const sorted=[...objects].sort((a,b)=>b.y-a.y),first=sorted[0],size=effectiveTextSize(first),ts=textScale(first);
 if(sorted.length<2||sorted.length>20||sorted.some((o,i)=>o.kind!=='text'||o.text.includes('\n')||o.fontRef!==first.fontRef||o.color!==first.color||Math.abs(effectiveTextSize(o)-size)>.05||JSON.stringify(o.spacing)!==JSON.stringify(first.spacing)||Math.abs(o.x-first.x)>Math.max(1,size*.3)||o.tm.slice(0,4).some((n,j)=>Math.abs(n-first.tm[j])>.00001)||o.parent.some((n,j)=>Math.abs(n-first.parent[j])>.00001)||Math.abs(o.tm[1])+Math.abs(o.tm[2])+Math.abs(o.parent[1])+Math.abs(o.parent[2])>.00001||(i>0&&(sorted[i-1].y-o.y<size*.7||sorted[i-1].y-o.y>size*2))))throw Error('Bitte benachbarte Zeilen mit gleicher Formatierung wählen.');
 const dist=(first.y-sorted.at(-1).y)/(sorted.length-1);if(sorted.some((o,i)=>Math.abs(first.y-o.y-i*dist)>size*.15))throw Error('Uneinheitlicher Zeilenabstand.');
 const refs=contentStreams(doc,p,lib),entries=sorted.map(o=>({o,i:refs.findIndex(r=>String(r)===o.ref)}));if(entries.some(e=>e.i<0))throw Error('PDF-Inhalt wurde inzwischen geändert.');
 for(const {o,i} of entries.sort((a,b)=>b.i-a.i||b.o.start-a.o.start)){
  const current={...o,ref:String(contentStreams(doc,p,lib)[i])};
  if(o===first)await editNativeText(doc,p,lib,{...current,step:dist/ts.y},{...opt,maxLines:sorted.length});
  else replaceBlock(doc,p,lib,current,o.nativeRun?(o.preShow?o.preShow+'\n':'')+'<> Tj':o.empty||'');
 }
}
export async function editNativeImage(doc,p,lib,obj,opt){
 let x=num(opt.x),y=num(opt.y),w=num(opt.width),h=num(opt.height);const angle=num(opt.angle)*Math.PI/180;
 if(w<=0||h<=0||w>10000||h>10000)throw Error('Ungültige Bildgröße.');
 let name=obj.name;if(opt.file){const raw=new Uint8Array(await opt.file.arrayBuffer());const img=opt.file.type==='image/png'||/\.png$/i.test(opt.file.name)?await doc.embedPng(raw):await doc.embedJpg(raw);name=String(p.node.newXObject('AlpineImage',img.ref));if(opt.fitReplacement){const cw=1-(Number(opt.crop[0])+Number(opt.crop[2]))/100,ch=1-(Number(opt.crop[1])+Number(opt.crop[3]))/100,ratio=img.width*cw/(img.height*ch);if(!(ratio>0))throw Error('Ungültiger Zuschnitt.');const nw=Math.min(w,h*ratio),nh=nw/ratio,dx=(w-nw)/2,dy=(h-nh)/2,sg=obj.flip?-1:1;x+=Math.cos(angle)*dx-Math.sin(angle)*dy*sg;y+=Math.sin(angle)*dx+Math.cos(angle)*dy*sg;w=nw;h=nh}}
 const [left,top,right,bottom]=opt.crop.map(v=>num(v)/100);if([left,right,top,bottom].some(v=>v<0||v>=1)||left+right>=1||top+bottom>=1)throw Error('Ungültiger Zuschnitt (Ränder zusammen unter 100 %).');
 const sign=obj.flip?-1:1,fx=opt.mirrorX?-1:1,fy=opt.mirrorY?-1:1,ax=w*Math.cos(angle),ay=w*Math.sin(angle),bx=-sign*h*Math.sin(angle),by=sign*h*Math.cos(angle),global=[fx*ax,fx*ay,fy*bx,fy*by,x+(fx<0?ax:0)+(fy<0?bx:0),y+(fx<0?ay:0)+(fy<0?by:0)],m=matrix(inverse(obj.parent||identity),global);let draw='q\n'+m.map(fmt).join(' ')+' cm\n';
 if(left||top||right||bottom){const sx=1/(1-left-right),sy=1/(1-top-bottom);draw+='0 0 1 1 re W n\n'+[sx,0,0,sy,-left*sx,-bottom*sy].map(fmt).join(' ')+' cm\n'}
 draw+=name+' Do\nQ';replaceBlock(doc,p,lib,obj,draw);
}

export function editNativeVector(doc,p,lib,obj,opt){if(obj.kind!=='vector')throw Error('Keine unterstützte Vektorgrafik.');replaceBlock(doc,p,lib,obj,vectorSource(obj,opt))}
export function deleteNativeGraphic(doc,p,lib,obj){if(!['vector','image'].includes(obj.kind))throw Error('Nicht unterstütztes Grafikobjekt.');replaceBlock(doc,p,lib,obj,'')}
export function duplicateNativeGraphic(doc,p,lib,obj,dx=12,dy=-12){if(!['vector','image'].includes(obj.kind))throw Error('Nicht unterstütztes Grafikobjekt.');const m=matrix(inverse(obj.parent),matrix([1,0,0,1,dx,dy],obj.parent));replaceBlock(doc,p,lib,obj,obj.original+'\nq\n'+m.map(fmt).join(' ')+' cm\n'+obj.original+'\nQ')}
export function reorderNativeGraphic(doc,p,lib,obj,direction){
 if(![-1,1].includes(direction))throw Error('Ungültige Reihenfolge.');
 const same=scanNativeObjects(doc,p,lib,'graphic').filter(o=>o.ref===obj.ref&&o.depth===obj.depth&&o.parent.every((n,i)=>near(n,obj.parent[i]))).sort((a,b)=>a.start-b.start),index=same.findIndex(o=>o.start===obj.start&&o.original===obj.original),other=same[index+direction];
 if(index<0||!other)throw Error('Keine benachbarte, sicher umsortierbare Grafik im gleichen Inhaltsblock.');
 const a=direction<0?other:obj,b=direction<0?obj:other;
 const refs=contentStreams(doc,p,lib),old=doc.context.lookup(refs.find(r=>String(r)===a.ref)),data=binaryString(lib.decodePDFRawStream(old).decode()),gap=data.slice(a.end,b.start);
 if(b.start<a.end||!/^[\s\0]*$/.test(gap))throw Error('Zwischen den Grafiken befinden sich weitere PDF-Inhalte. Reihenfolge bleibt unverändert.');
 const original=data.slice(a.start,b.end);if(data.slice(a.start,a.end)!==a.original||data.slice(b.start,b.end)!==b.original)throw Error('Grafik wurde inzwischen geändert.');
 replaceBlock(doc,p,lib,{...a,end:b.end,original},b.original+gap+a.original)
}

export function addNativeLink(doc,p,lib,rect,url){
 if(!/^(https?:\/\/|mailto:)/i.test(url))throw Error('Nur HTTP-, HTTPS- und Mailto-Adressen werden unterstützt.');
 const n=lib.PDFName.of,action=doc.context.obj({S:n('URI'),URI:lib.PDFString.of(url.replace(/[\\()]/g,c=>'\\'+c))}),annot=doc.context.obj({Type:n('Annot'),Subtype:n('Link'),Rect:rect,Border:[0,0,0],A:action});p.node.addAnnot(doc.context.register(annot))
}

// Mixed-format batch: each object retains its own original font, color, spacing
// and paint order. Geometry-only changes replay original operators exactly.
export async function editMixedTextBlock(doc,p,lib,entries,anchor,delta,factor=1){
 if(!Array.isArray(entries)||!entries.length||entries.length>40||!Number.isFinite(factor)||factor<.25||factor>4||![...anchor,...delta].every(Number.isFinite))throw Error('Ungültiger Textblock.');
 p.node.normalize();const refs=contentStreams(doc,p,lib),seen=new Set(),crop=p.getCropBox(),changes=[];
 for(const entry of entries){
  const o=entry.object,i=refs.findIndex(r=>String(r)===o.ref),key=o.ref+':'+o.start;
  if(i<0||seen.has(key)||o.kind!=='text'||!o.tm||!o.parent||!Array.isArray(entry.box)||entry.box.length!==4||!entry.box.every(Number.isFinite))throw Error('Textblock enthält ein nicht unterstütztes Objekt.');
  seen.add(key);const [x0,y0,x1,y1]=entry.box,tx=x=>anchor[0]+(x-anchor[0])*factor+delta[0],ty=y=>anchor[1]+(y-anchor[1])*factor+delta[1],x=tx(o.x),y=ty(o.y);
  if(tx(x0)<crop.x-.1||ty(y0)<crop.y-.1||tx(x1)>crop.x+crop.width+.1||ty(y1)>crop.y+crop.height+.1)throw Error('Der Textblock würde über den Seitenrand reichen.');
  const width=Math.max(1,Math.min(Math.max(x1-x0,Math.min(Number(entry.wrapWidth)||x1-x0,Math.max(x1-x0,180)))*factor,crop.x+crop.width-x)),size=o.size*factor;
  checkedSize(o,size);changes.push({o,i,x,y,width,size,text:String(entry.text)});
 }
 // Refuse overlaps in source spans and verify all source bytes before any write.
 for(const c of changes){const st=doc.context.lookup(refs[c.i]),src=binaryString(lib.decodePDFRawStream(st).decode());if(src.slice(c.o.start,c.o.end)!==c.o.original||changes.some(b=>b!==c&&b.i===c.i&&b.o.start<c.o.end&&b.o.end>c.o.start))throw Error('PDF-Inhalt wurde inzwischen geändert.')}
 const geom=factor!==1||delta.some(v=>Math.abs(v)>.00001),global=[factor,0,0,factor,anchor[0]*(1-factor)+delta[0],anchor[1]*(1-factor)+delta[1]];
 for(const c of changes.sort((a,b)=>b.i-a.i||b.o.start-a.o.start)){
  const o={...c.o,ref:String(contentStreams(doc,p,lib)[c.i])};
  if(c.text===o.text){if(!geom)continue;const local=matrix(inverse(o.parent),matrix(global,o.parent));
   if(o.nativeRun){const tm=matrix(local,o.tm);replaceBlock(doc,p,lib,o,(o.preShow?o.preShow+'\n':'')+tm.map(fmt).join(' ')+' Tm\n'+(o.showOriginal||o.original)+'\n'+o.tm.map(fmt).join(' ')+' Tm')}
   else replaceBlock(doc,p,lib,o,(o.empty||'')+'\nq\n'+local.map(fmt).join(' ')+' cm\n'+o.original+'\nQ');
  }else await editNativeText(doc,p,lib,o,{text:c.text,font:o.font,size:c.size,color:o.color,x:c.x,y:c.y,wrap:true,wrapWidth:c.width,maxLines:Math.max(1,o.text.split('\n').length)});
 }
}

// Object operations act on verified native content spans, not raster overlays.
// Selection geometry is passed in PDF coordinates and all writes are atomic.
function objectBatch(doc,p,lib,objects){
 if(!objects.length||objects.length>60)throw Error('Bitte 1 bis 60 Objekte auswählen.');
 p.node.normalize();const refs=contentStreams(doc,p,lib),data=new Map(),entries=[];
 for(const o of objects){
  if(!['text','image','vector'].includes(o.kind)||!o.parent||o.layerKey)throw Error('Dieses PDF-Objekt ist nicht sicher bearbeitbar.');
  const i=refs.findIndex(r=>String(r)===o.ref);if(i<0)throw Error('Objekt nicht mehr vorhanden.');
  if(!data.has(i)){const st=doc.context.lookup(refs[i]);data.set(i,binaryString(lib.decodePDFRawStream(st).decode()))}
  const src=data.get(i);if(src.slice(o.start,o.end)!==o.original||entries.some(e=>e.i===i&&e.o.start<o.end&&o.start<e.o.end))throw Error('Auswahl überschneidet sich oder wurde verändert.');
  entries.push({o,i,src});
 }
 return {refs,data,entries};
}
function writeBatch(doc,p,lib,batch,patches){
 for(const [i,s] of batch.data){
  let next=s;for(const e of patches.filter(e=>e.i===i).sort((a,b)=>b.start-a.start))next=next.slice(0,e.start)+e.source+next.slice(e.end);
  if(next!==s)batch.refs[i]=doc.context.register(doc.context.flateStream(binaryBytes(next)));
 }
 p.node.set(lib.PDFName.of('Contents'),doc.context.obj(batch.refs));
}
export function moveNativeObjects(doc,p,lib,entries){
 const batch=objectBatch(doc,p,lib,entries.map(e=>e.object)),crop=p.getCropBox(),patches=[];
 for(let i=0;i<entries.length;i++){
  const {object:o,box,dx,dy}=entries[i],{i:stream}=batch.entries[i];
  if(![...box,dx,dy].every(Number.isFinite)||box[0]+dx<crop.x-.2||box[1]+dy<crop.y-.2||box[2]+dx>crop.x+crop.width+.2||box[3]+dy>crop.y+crop.height+.2)throw Error('Die Auswahl würde über den Seitenrand reichen.');
  if(Math.abs(dx)+Math.abs(dy)<.00001)continue;
  const local=matrix(inverse(o.parent),matrix([1,0,0,1,dx,dy],o.parent));
  const source=o.nativeRun?(o.preShow?o.preShow+'\n':'')+matrix(local,o.tm).map(fmt).join(' ')+' Tm\n'+(o.showOriginal||o.original)+'\n'+o.tm.map(fmt).join(' ')+' Tm':(o.kind==='text'?(o.empty||'')+'\n':'')+'q\n'+local.map(fmt).join(' ')+' cm\n'+o.original+'\nQ';
  patches.push({i:stream,start:o.start,end:o.end,source});
 }
 writeBatch(doc,p,lib,batch,patches);
}
function rgbOperator(hex){return [1,3,5].map(i=>fmt(parseInt(hex.slice(i,i+2),16)/255)).join(' ')+' rg'}
function independentObject(o,resourceName=o.fontKey||o.name,delta=[0,0]){
 const parent=matrix([1,0,0,1,...delta],o.parent);
 let source=o.original;
 const alias=(src,old,name)=>{if(!old||old===name)return src;let result=src;const ts=tokens(src);if(!ts)throw Error('PDF-Ressource kann nicht eindeutig kopiert werden.');for(const t of ts.filter(t=>t.t===old).reverse())result=result.slice(0,t.start)+name+result.slice(t.end);return result};
 if(o.kind==='text'){
  if(o.nativeRun){const sp=o.spacing||{};source=['BT',resourceName+' '+fmt(o.size)+' Tf',fmt(sp.tc||0)+' Tc',fmt(sp.tw||0)+' Tw',fmt(sp.tz??100)+' Tz','0 Tr','0 Ts',o.tm.map(fmt).join(' ')+' Tm',o.showOriginal||o.original,'ET'].join('\n')}
  else {source=alias(source,o.fontKey,resourceName);const sp=o.spacing||{};source=source.replace(/^BT\b/,'BT\n'+resourceName+' '+fmt(o.size)+' Tf\n'+fmt(sp.tc||0)+' Tc\n'+fmt(sp.tw||0)+' Tw\n'+fmt(sp.tz??100)+' Tz\n'+fmt(o.step||o.size*1.25)+' TL')}
  source=rgbOperator(o.color)+'\n'+source;
 }else if(o.kind==='image')source=alias(source,o.name,resourceName);
 return 'q\n'+parent.map(fmt).join(' ')+' cm\n'+source+'\nQ';
}
// Reorder only adjacent objects with identical graphics-state ancestry and no
// intervening instructions. Native runs inside BT are not reordered.
export function reorderNativeObjects(doc,p,lib,objects,direction,items=[]){
 if(![-1,1].includes(direction))throw Error('Ungültige Reihenfolge.');
 const all=[...scanNativeObjects(doc,p,lib,'text',items),...scanNativeObjects(doc,p,lib,'graphic')].filter(o=>o.kind!=='textbox'&&!o.nativeRun).sort((a,b)=>a.stream-b.stream||a.start-b.start);
 const chosen=objects.map(o=>all.findIndex(a=>a.ref===o.ref&&a.start===o.start&&a.original===o.original)).sort((a,b)=>a-b);
 if(chosen.some((n,i)=>n<0||(i&&n!==chosen[i-1]+1)))throw Error('Nur unmittelbar benachbarte, vollständig isolierte Objekte lassen sich gemeinsam umsortieren.');
 const lo=chosen[0]+(direction<0?-1:0),hi=chosen.at(-1)+(direction>0?1:0);
 if(lo<0||hi>=all.length)throw Error('Kein benachbartes Objekt in dieser Richtung.');
 const block=all.slice(lo,hi+1),batch=objectBatch(doc,p,lib,block),first=batch.entries[0],last=batch.entries.at(-1);
 if(batch.entries.some((e,i)=>e.i!==first.i||e.o.parent.some((n,j)=>!near(n,first.o.parent[j]))||(i&&!/^[\s\0]*$/.test(first.src.slice(block[i-1].end,e.o.start)))))throw Error('Zwischen den Objekten liegt anderer PDF-Inhalt. Reihenfolge unverändert.');
 const order=direction>0?[block.at(-1),...block.slice(0,-1)]:[...block.slice(1),block[0]];
 // State-changing text operators are replayed without glyphs in the original order.
 const local=order.every(o=>o.kind!=='text')?order.map(o=>o.original).join('\n'):order.map(o=>independentObject({...o,parent:identity})).join('\n')+'\n'+block.filter(o=>o.kind==='text').map(o=>o.empty).join('\n');
 writeBatch(doc,p,lib,batch,[{i:first.i,start:first.o.start,end:last.o.end,source:local}]);
}
function portableContext(doc,p,lib,obj){
 const refs=contentStreams(doc,p,lib),stack=[];let unsafe=false;
 for(const r of refs){
  const st=doc.context.lookup(r),raw=st instanceof lib.PDFRawStream?lib.decodePDFRawStream(st).decode():st instanceof lib.PDFContentStream?st.getUnencodedContents():null;
  if(!raw)throw Error('Nicht unterstützter PDF-Inhaltsstrom.');
  const ts=tokens(binaryString(raw));if(!ts)throw Error('Objekt liegt in einem komplexen PDF-Inhaltsstrom.');
  for(const t of ts){
   if(String(r)===obj.ref&&t.start>=obj.start)return !unsafe;
   if(t.t==='q')stack.push(unsafe);else if(t.t==='Q')unsafe=stack.pop()??true;
   else if(['W','W*','gs','CS','cs','SC','SCN','sc','scn','k','K','sh'].includes(t.t))unsafe=true;
  }
 }
 return false;
}
export function copyNativeObjects(doc,p,lib,entries){
 const batch=objectBatch(doc,p,lib,entries.map(e=>e.object)),resources=p.node.Resources();
 return batch.entries.map(({o},i)=>{
  if(!portableContext(doc,p,lib,o))throw Error('Objekt verwendet eine übergeordnete Maske, Transparenz oder einen Sonderfarbraum. Kopieren abgebrochen.');
  const category=o.kind==='text'?'Font':o.kind==='image'?'XObject':null,key=o.fontKey||o.name;
  let ref=null;
  if(category){
   const value=resources.lookupMaybe(lib.PDFName.of(category),lib.PDFDict)?.get(lib.PDFName.of(key.slice(1)));
   if(!(value instanceof lib.PDFRef))throw Error('Direkte PDF-Ressource kann nicht sicher zwischen Seiten kopiert werden.');
   ref={objectNumber:value.objectNumber,generationNumber:value.generationNumber};
  }
  return {object:o,box:entries[i].box.slice(),category,ref};
 }).sort((a,b)=>a.object.stream-b.object.stream||a.object.start-b.object.start);
}
export function pasteNativeObjects(doc,p,lib,clipboard,dx=0,dy=0){
 if(!clipboard.length||clipboard.length>60||![dx,dy].every(Number.isFinite))throw Error('Zwischenablage ist leer oder ungültig.');
 const crop=p.getCropBox(),names=lib.PDFName;
 for(const {box,ref} of clipboard){
  if(box[0]+dx<crop.x-.2||box[1]+dy<crop.y-.2||box[2]+dx>crop.x+crop.width+.2||box[3]+dy>crop.y+crop.height+.2)throw Error('Auswahl passt nicht vollständig auf die Zielseite.');
  if(ref&&!doc.context.lookup(lib.PDFRef.of(ref.objectNumber,ref.generationNumber)))throw Error('PDF-Ressource nicht mehr vorhanden.');
 }
 p.node.normalize();
 const lines=clipboard.map(({object:o,category,ref})=>{
  let key=o.fontKey||o.name;if(category){const r=lib.PDFRef.of(ref.objectNumber,ref.generationNumber);key=String(category==='Font'?p.node.newFontDictionary('AlpineCopyFont',r):p.node.newXObject('AlpineCopyImage',r))}
  return independentObject(o,key,[dx,dy]);
 });
 p.node.addContentStream(doc.context.register(doc.context.flateStream(binaryBytes(lines.join('\n')))));
}
