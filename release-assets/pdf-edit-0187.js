/* Native editing of isolated, simple content objects. No rasterization or cover-up. */
const N='[-+]?(?:\\d+(?:\\.\\d*)?|\\.\\d+)';
const number= new RegExp('^'+N+'$');
const num=v=>{const n=Number(v);if(!Number.isFinite(n))throw Error('Ungültiger Zahlenwert.');return n};
const hexColor=(v,l)=>l.rgb(...[1,3,5].map(i=>parseInt(v.slice(i,i+2),16)/255));
const rgbHex=vals=>'#'+vals.map(v=>Math.round(Math.max(0,Math.min(1,v))*255).toString(16).padStart(2,'0')).join('');
const fmt=n=>String(Math.round(n*1e5)/1e5);
const matrix=(a,b)=>[a[0]*b[0]+a[2]*b[1],a[1]*b[0]+a[3]*b[1],a[0]*b[2]+a[2]*b[3],a[1]*b[2]+a[3]*b[3],a[0]*b[4]+a[2]*b[5]+a[4],a[1]*b[4]+a[3]*b[5]+a[5]];
const builtin=['Helvetica','Helvetica-Bold','Helvetica-Oblique','Helvetica-BoldOblique','Times-Roman','Times-Bold','Times-Italic','Times-BoldItalic','Courier','Courier-Bold','Courier-Oblique','Courier-BoldOblique'];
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
function decodeString(s){
 if(s[0]==='<'){let h=s.slice(1,-1).replace(/\s/g,'');if(!/^[a-f0-9]*$/i.test(h))return null;if(h.length%2)h+='0';return new TextDecoder('windows-1252').decode(Uint8Array.from(h.match(/../g)||[],v=>parseInt(v,16)))}
 if(s[0]==='('){let v=s.slice(1,-1);if(/[^\x20-\x7e]/.test(v)||/\\(?![()\\])/.test(v))return null;return v.replace(/\\([()\\])/g,'$1')}return null
}
function parseText(t,resources,lib){
 if(t[0]!=='q'||t[1]!=='BT'||t.at(-2)!=='ET'||t.at(-1)!=='Q')return null;
 let font,sz,tm,txt,color=[0,0,0],seen=false;
 let i=2;while(i<t.length-2){if(t[i]==='T*'&&seen){i++;continue}
 if(t.slice(i,i+3).every(v=>number.test(v))&&t[i+3]==='rg'&&!seen){color=t.slice(i,i+3).map(Number);i+=4;continue}
 if(number.test(t[i])&&t[i+1]==='g'&&!seen){color=Array(3).fill(+t[i]);i+=2;continue}
 if(t[i].startsWith('/')&&number.test(t[i+1])&&t[i+2]==='Tf'&&!font&&!seen){font=t[i];sz=+t[i+1];i+=3;continue}
 if(number.test(t[i])&&t[i+1]==='TL'&&!seen){i+=2;continue}
 if(t.slice(i,i+6).length===6&&t.slice(i,i+6).every(v=>number.test(v))&&t[i+6]==='Tm'&&!tm&&!seen){tm=t.slice(i,i+6).map(Number);i+=7;continue}
 if((t[i].startsWith('<')||t[i].startsWith('('))&&t[i+1]==='Tj'&&!seen){txt=decodeString(t[i]);seen=true;i+=2;continue}
 return null}
 if(!font||!sz||!tm||!txt||txt.includes('\ufffd')||Math.abs(tm[0]-1)>1e-5||Math.abs(tm[1])>1e-5||Math.abs(tm[2])>1e-5||Math.abs(tm[3]-1)>1e-5)return null;
 const fonts=resources.lookupMaybe(lib.PDFName.of('Font'),lib.PDFDict),d=fonts?.lookupMaybe(lib.PDFName.of(font.slice(1)),lib.PDFDict);
 if(!d)return null;const subtype=d.get(lib.PDFName.of('Subtype'))?.toString(),base=d.get(lib.PDFName.of('BaseFont'))?.toString().slice(1),encoding=d.get(lib.PDFName.of('Encoding'))?.toString();
 if(subtype!=='/Type1'||!builtin.includes(base)||encoding!=='/WinAnsiEncoding')return null;
 return {kind:'text',text:txt,x:tm[4],y:tm[5],size:sz,font:base,color:rgbHex(color)}
}
function parseImage(t,resources,lib){
 if(t[0]!=='q'||t.at(-1)!=='Q')return null;let m=[1,0,0,1,0,0],i=1;
 while(i<t.length-1&&t.slice(i,i+6).length===6&&t.slice(i,i+6).every(v=>number.test(v))&&t[i+6]==='cm'){m=matrix(m,t.slice(i,i+6).map(Number));i+=7}
 if(i!==t.length-3||!t[i].startsWith('/')||t[i+1]!=='Do')return null;
 const name=t[i],xs=resources.lookupMaybe(lib.PDFName.of('XObject'),lib.PDFDict),object=xs?.lookup(lib.PDFName.of(name.slice(1)));
 if(!object?.dict||object.dict.get(lib.PDFName.of('Subtype'))?.toString()!=='/Image')return null;
 const w=Math.hypot(m[0],m[1]),h=Math.hypot(m[2],m[3]);if(w<.01||h<.01||m[0]*m[3]-m[1]*m[2]<=0||Math.abs(m[0]*m[2]+m[1]*m[3])/(w*h)>1e-4)return null;
 return {kind:'image',name,x:m[4],y:m[5],width:w,height:h,angle:Math.atan2(m[1],m[0])*180/Math.PI}
}
const binaryString=bytes=>{let s='';for(let i=0;i<bytes.length;i+=8192)s+=String.fromCharCode(...bytes.subarray(i,i+8192));return s};
const binaryBytes=s=>Uint8Array.from(s,c=>c.charCodeAt(0));
function contentStreams(doc,p,lib){const contents=p.node.get(lib.PDFName.of('Contents'));if(!contents)return [];const v=doc.context.lookup(contents);return v instanceof lib.PDFArray?Array.from({length:v.size()},(_,i)=>v.get(i)):[contents]}
export function scanNativeObjects(doc,p,lib,kind){
 const resources=p.node.Resources();if(!resources)return [];const matches=[],refs=contentStreams(doc,p,lib);
 for(let stream=0;stream<refs.length;stream++){try{const st=doc.context.lookup(refs[stream]);if(!(st instanceof lib.PDFRawStream))continue;const data=lib.decodePDFRawStream(st).decode();if(data.length>8*1024*1024)continue;const s=binaryString(data),ts=tokens(s);if(!ts)continue;
 // Only isolated q/Q blocks; never infer coordinates across unknown graphics state.
 let depth=0,start=-1;for(let i=0;i<ts.length;i++){if(ts[i].t==='q'){if(depth++===0)start=i}else if(ts[i].t==='Q'){if(depth<=0){depth=0;continue}if(--depth===0&&start>=0){const arr=ts.slice(start,i+1).map(x=>x.t);const match=kind==='text'?parseText(arr,resources,lib):parseImage(arr,resources,lib);if(match)matches.push({...match,stream,ref:String(refs[stream]),start:ts[start].start,end:ts[i].end,original:s.slice(ts[start].start,ts[i].end)});start=-1}}else if(depth===0){/* any outer graphics operators make this stream ineligible */matches.splice(0,matches.length,...matches.filter(m=>m.stream!==stream));break}}
 }catch{/* unknown stream or resources; do not modify */}}
 return matches
}
function replaceBlock(doc,p,lib,obj,newSource){
 const refs=contentStreams(doc,p,lib),index=refs.findIndex(r=>String(r)===obj.ref);if(index<0)throw Error('PDF-Inhaltsstrom nicht mehr vorhanden.');const old=doc.context.lookup(refs[index]);const s=binaryString(lib.decodePDFRawStream(old).decode());if(s.slice(obj.start,obj.end)!==obj.original)throw Error('Das PDF-Objekt wurde inzwischen verändert.');
 const next=s.slice(0,obj.start)+newSource+s.slice(obj.end);refs[index]=doc.context.register(doc.context.flateStream(binaryBytes(next)));p.node.set(lib.PDFName.of('Contents'),doc.context.obj(refs));
}
export async function editNativeText(doc,p,lib,obj,opt){
 if(!builtin.includes(opt.font))throw Error('Schriftart wird nicht unterstützt.');
 const font=await doc.embedFont(opt.font),k=p.node.newFontDictionary(font.name,font.ref),size=num(opt.size),x=num(opt.x),y=num(opt.y);
 if(size<1||size>200)throw Error('Schriftgröße muss zwischen 1 und 200 pt liegen.');
 const lines=String(opt.text).split(/\r?\n/);const ops=lines.map((line,i)=>lib.drawText(font.encodeText(line),{font:k,size,color:hexColor(opt.color,lib),x,y:y-i*size*1.25,rotate:lib.degrees(0),xSkew:lib.degrees(0),ySkew:lib.degrees(0)}).map(String).join('\n')).join('\n');
 replaceBlock(doc,p,lib,obj,ops);
}
export async function editNativeImage(doc,p,lib,obj,opt){
 const x=num(opt.x),y=num(opt.y),w=num(opt.width),h=num(opt.height),angle=num(opt.angle)*Math.PI/180;
 if(w<=0||h<=0||w>10000||h>10000)throw Error('Ungültige Bildgröße.');
 let name=obj.name;if(opt.file){const raw=new Uint8Array(await opt.file.arrayBuffer());const img=opt.file.type==='image/png'||/\.png$/i.test(opt.file.name)?await doc.embedPng(raw):await doc.embedJpg(raw);name=String(p.node.newXObject('AlpineImage',img.ref))}
 const [left,top,right,bottom]=opt.crop.map(v=>num(v)/100);if([left,right,top,bottom].some(v=>v<0||v>=1)||left+right>=1||top+bottom>=1)throw Error('Ungültiger Zuschnitt (Ränder zusammen unter 100 %).');
 const m=[w*Math.cos(angle),w*Math.sin(angle),-h*Math.sin(angle),h*Math.cos(angle),x,y];let draw='q\n'+m.map(fmt).join(' ')+' cm\n';
 if(left||top||right||bottom){const sx=1/(1-left-right),sy=1/(1-top-bottom);draw+='0 0 1 1 re W n\n'+[sx,0,0,sy,-left*sx,-bottom*sy].map(fmt).join(' ')+' cm\n'}
 draw+=name+' Do\nQ';replaceBlock(doc,p,lib,obj,draw);
}
export function addNativeLink(doc,p,lib,rect,url){
 if(!/^(https?:\/\/|mailto:)/i.test(url))throw Error('Nur HTTP-, HTTPS- und Mailto-Adressen werden unterstützt.');
 const n=lib.PDFName.of,action=doc.context.obj({S:n('URI'),URI:lib.PDFString.of(url.replace(/[\\()]/g,c=>'\\'+c))}),annot=doc.context.obj({Type:n('Annot'),Subtype:n('Link'),Rect:rect,Border:[0,0,0],A:action});p.node.addAnnot(doc.context.register(annot))
}
