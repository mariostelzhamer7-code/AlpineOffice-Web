// Isolated painted paths: only operators with understood geometry and graphics state.
const ident=[1,0,0,1,0,0],num=s=>/^[-+]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(s);
const mult=(a,b)=>[a[0]*b[0]+a[2]*b[1],a[1]*b[0]+a[3]*b[1],a[0]*b[2]+a[2]*b[3],a[1]*b[2]+a[3]*b[3],a[0]*b[4]+a[2]*b[5]+a[4],a[1]*b[4]+a[3]*b[5]+a[5]];
const pt=(m,x,y)=>[m[0]*x+m[2]*y+m[4],m[1]*x+m[3]*y+m[5]];
const fmt=n=>String(Math.round(n*1e6)/1e6);
function inv(m){const d=m[0]*m[3]-m[1]*m[2];if(Math.abs(d)<1e-10)throw Error('Grafiktransformation nicht invertierbar.');return[m[3]/d,-m[1]/d,-m[2]/d,m[0]/d,(m[2]*m[5]-m[3]*m[4])/d,(m[1]*m[4]-m[0]*m[5])/d]}
const hex=a=>'#'+a.map(n=>Math.round(Math.max(0,Math.min(1,n))*255).toString(16).padStart(2,'0')).join('');
const color=(s,op)=>{if(!/^#[0-9a-f]{6}$/i.test(s))throw Error('Ungültige Grafikfarbe.');return [1,3,5].map(i=>fmt(parseInt(s.slice(i,i+2),16)/255)).join(' ')+' '+op};
export function parseVector(t,parent){
 if(t[0]!=='q'||t.at(-1)!=='Q'||t.length>40000)return null;
 let m=ident.slice(),points=[],i=1,depth=0,paint='',fill=null,stroke=null,width=null,curves=0,closed=false,rects=0,path=[],styles=[],seenPath=false;
 const args=n=>t.slice(i,i+n).length===n&&t.slice(i,i+n).every(num);
 while(i<t.length-1){
  const k=t[i];if(k==='q'){if(depth||paint)return null;depth++;i++;continue}
  if(k==='Q'){if(depth!==1)return null;depth--;i++;continue}
  if(paint)return null;
  let handled=false;
  for(const [op,n] of [['cm',6],['rg',3],['RG',3],['g',1],['G',1],['w',1],['J',1],['j',1],['M',1]]){
   if(args(n)&&t[i+n]===op){if(seenPath||depth)return null;const a=t.slice(i,i+n).map(Number);if(a.some(v=>!Number.isFinite(v)))return null; if(op==='cm')m=mult(m,a);else if(op==='rg'||op==='g')fill=hex(op==='g'?Array(3).fill(a[0]):a);else if(op==='RG'||op==='G')stroke=hex(op==='G'?Array(3).fill(a[0]):a);else if(op==='w')width=a[0];else styles.push(a.map(fmt).join(' ')+' '+op);i+=n+1;handled=true;break}
  }
  if(handled)continue;
  if(k==='['&&!seenPath&&!depth){let j=i+1;while(j<t.length-1&&num(t[j]))j++;if(t[j]!==']'||!num(t[j+1])||t[j+2]!=='d')return null;styles.push(t.slice(i,j+3).join(' '));i=j+3;continue}
  for(const [op,n] of [['m',2],['l',2],['c',6],['v',4],['y',4],['re',4]]){
   if(args(n)&&t[i+n]===op){const a=t.slice(i,i+n).map(Number);if(a.some(v=>!Number.isFinite(v)))return null;seenPath=true;path.push(a.map(fmt).join(' ')+' '+op);if(op==='re'){const [x,y,w,h]=a;points.push([x,y],[x+w,y],[x,y+h],[x+w,y+h]);rects++;closed=true}else{for(let j=0;j<a.length;j+=2)points.push([a[j],a[j+1]]);if(['c','v','y'].includes(op))curves++}i+=n+1;handled=true;break}
  }
  if(handled)continue;
  if(k==='h'&&seenPath){closed=true;path.push('h');i++;continue}
  if(['S','s','f','F','f*','B','B*','b','b*'].includes(k)&&seenPath&&!depth){paint=k;i++;continue}
  return null;
 }
 if(depth||!paint||points.length<2)return null;const hasFill=/[fFbB]/.test(paint),hasStroke=/[SsBb]/.test(paint);
 if((hasFill&&!fill)||(hasStroke&&(!stroke||width===null||width<0)))return null;
 const gm=mult(parent,m),pts=points.map(a=>pt(gm,...a));if(pts.some(a=>a.some(v=>!Number.isFinite(v)||Math.abs(v)>1e7)))return null;
 const xx=pts.map(a=>a[0]),yy=pts.map(a=>a[1]),x=Math.min(...xx),y=Math.min(...yy),w=Math.max(...xx)-x,h=Math.max(...yy)-y;
 if(w<.001&&h<.001)return null;
 return {kind:'vector',name:curves?'Kurvenform':rects?'Rechteck':closed?'Geschlossene Form':'Linie / Pfad',x,y,width:Math.max(.01,w),height:Math.max(.01,h),trueWidth:w,trueHeight:h,parent,local:m,fill,stroke,strokeWidth:width??1,hasFill,hasStroke,paint,path,styles,closed:closed||/^[sb]/.test(paint)}
}
export function vectorSource(obj,opt){
 const x=Number(opt.x),y=Number(opt.y),w=Number(opt.width),h=Number(opt.height),angle=Number(opt.angle||0)*Math.PI/180,sw=Number(opt.strokeWidth);
 if(![x,y,w,h,angle,sw].every(Number.isFinite)||w<=0||h<=0||w>10000||h>10000||sw<0||sw>100)throw Error('Ungültige Größe oder Linienstärke.');
 const hasFill=!!opt.hasFill,hasStroke=!!opt.hasStroke;if(!hasFill&&!hasStroke)throw Error('Mindestens Füllung oder Kontur aktivieren.');
 const sx=obj.trueWidth<.001?1:w/obj.width,sy=obj.trueHeight<.001?1:h/obj.height,delta=mult([1,0,0,1,x,y],mult([Math.cos(angle),Math.sin(angle),-Math.sin(angle),Math.cos(angle),0,0],mult([sx,0,0,sy,0,0],[1,0,0,1,-obj.x,-obj.y])));
 const local=mult(inv(obj.parent),mult(delta,mult(obj.parent,obj.local)));
 const paint=hasFill?(hasStroke?(obj.paint.includes('*')?'B*':'B'):(obj.paint.includes('*')?'f*':'f')):'S';
 const path=obj.closed&&obj.path.at(-1)!=='h'?[...obj.path,'h']:obj.path;
 return ['q',hasFill?color(opt.fill,'rg'):'',hasStroke?color(opt.stroke,'RG'):'',hasStroke?fmt(sw)+' w':'',...obj.styles,local.map(fmt).join(' ')+' cm',...path,paint,'Q'].filter(Boolean).join('\n')
}
