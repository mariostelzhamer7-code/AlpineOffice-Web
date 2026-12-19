from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]); assets=root/'assets'; js=next(assets.glob('index-*-0164.js')); css=next(assets.glob('index-*-0164.css')); doc=next(assets.glob('writer-docx*-0164.js')); sw=root/'sw.js'; html=root/'index.html'; worker=assets/'proof-worker-0138.js'; s=js.read_text(); d=doc.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a))
 s=s.replace(a,b)
def dr(a,b):
 global d
 assert d.count(a)==1,(a[:120],d.count(a))
 d=d.replace(a,b)
# Point-based borders: stored in points, accepted from previous pixel documents,
# exported as eighths of a point. Preserve fractional width in both units.
rep(r'je=/^(\d+(?:\.\d+)?)px (solid|double|dotted|dashed) rgb\((\d+), (\d+), (\d+)\)$/;function z(e){let t=je.exec(e);if(!t)return null;let[n,r,...i]=t.slice(1);return Number(n)<.5||Number(n)>8||i.some(e=>Number(e)>255)?null:{width:Number(n),style:r,color:i.map(e=>Number(e).toString(16).padStart(2,`0`)).join(``)}}',r'je=/^(\d+(?:\.\d+)?)(px|pt) (solid|double|dotted|dashed) rgb\((\d+), (\d+), (\d+)\)$/;function z(e){let t=je.exec(e);if(!t)return null;let[n,unit,r,...i]=t.slice(1);const width=Number(n)*(unit===`pt`?4/3:1);return width<.25||width>16||i.some(e=>Number(e)>255)?null:{width,style:r,color:i.map(e=>Number(e).toString(16).padStart(2,`0`)).join(``)}}')
rep('o=e(`input`,{type:`number`,min:.5,max:8,step:.5,value:`1`,required:!0}),s=e(`input`,{type:`color`,value:`#64748b`})','o=e(`input`,{type:`number`,min:.25,max:12,step:.25,value:`1`,required:!0,"aria-label":"Linienstärke (pt)"}),s=e(`input`,{type:`color`,value:`#64748b`})')
rep('o.valueAsNumber+`px `+a.value','o.valueAsNumber+`pt `+a.value')
rep('Linienstärke (px)','Linienstärke (pt)')
# Import native paragraph borders (not just HTML approximations).
dr('let fill=val(pr,"shd","fill");if(/^[0-9a-f]{6}$/i.test(fill||""))el.style.backgroundColor="#"+fill;};','''let fill=val(pr,"shd","fill");if(/^[0-9a-f]{6}$/i.test(fill||""))el.style.backgroundColor="#"+fill;const borders=child(pr,"pBdr");if(borders){for(const side of ["top","right","bottom","left"]){const b=child(borders,side);if(!b)continue;const type=attr(b),width=Number(attr(b,"sz"))/8,color=attr(b,"color");if(["nil","none"].includes(type)){el.style.removeProperty("border-"+side);continue}if(width>=.25&&width<=12)el.style.setProperty("border-"+side,width+"pt "+({single:"solid",double:"double",dotted:"dotted",dashed:"dashed"}[type]||"solid")+" "+(/^[0-9a-f]{6}$/i.test(color||"")?"#"+color:"#000000"))}}};''')
# Table borders use same point convention, preserve old px documents.
s=s.replace('Rahmenstärke (px)','Rahmenstärke (pt)')
rep('min:0,max:6,step:.5,value:1,"aria-label":"Rahmenstärke (pt)"','min:0,max:12,step:.25,value:1,"aria-label":"Rahmenstärke (pt)"')
rep('weight.valueAsNumber+"px "+borderStyle.value','weight.valueAsNumber+"pt "+borderStyle.value')
# The cell sanitizer only allowed px; permit pt as well.
s,n=re.subn(r'(\\d\+\(\?:\\\.\\d\+\)\?)px(?= \(\?:solid\|dashed\|dotted\|double\))',r'\1(?:px|pt)',s)
# Exact pattern below accounts for original regex order.
if n==0:
 rep(r'/^([0-9.]+px) (solid|double|dotted|dashed)',r'/^([0-9.]+(?:px|pt)) (solid|double|dotted|dashed)')
# DOCX cell border size correctly converts points.
dr('const width=parseFloat(cell.style.borderWidth);const edge=','const width=parseFloat(cell.style.borderWidth)*(cell.style.borderWidth.endsWith("pt")?4/3:1);const edge=')
# Italic toggle uses the actual selected text, including imported nested runs.
# Any italic character in a mixed selection -> normalize selection to nonitalic.
italic=r'''function alpToggleItalic(paper,selection){if(!selection||selection.collapsed)return false;const walk=document.createTreeWalker(paper,NodeFilter.SHOW_TEXT),runs=[];while(walk.nextNode()){const node=walk.currentNode;if(!node.length||node.parentElement.closest("[contenteditable=false]")||!selection.intersectsNode(node))continue;const start=node===selection.startContainer?selection.startOffset:0,end=node===selection.endContainer?selection.endOffset:node.length;if(end>start)runs.push({node,start,end,italic:/^(italic|oblique)/.test(getComputedStyle(node.parentElement).fontStyle)})}if(!runs.length)return false;const style=runs.some(r=>r.italic)?"normal":"italic",spans=[];for(const run of runs){let node=run.node;if(run.end<node.length)node.splitText(run.end);if(run.start)node=node.splitText(run.start);const span=document.createElement("span");span.style.fontStyle=style;node.replaceWith(span);span.append(node);spans.push(span)}const q=document.createRange();q.setStartBefore(spans[0]);q.setEndAfter(spans.at(-1));paper.focus({preventScroll:true});const active=getSelection();active.removeAllRanges();active.addRange(q);return true}
'''
rep('function alpSelectedBlocks(paper,selection){',italic+'function alpSelectedBlocks(paper,selection){')
rep('f(),i.focus({preventScroll:!0});let r=window.getSelection();n&&(r.removeAllRanges(),r.addRange(n)),c=void 0,e===`pointSize`?','f(),i.focus({preventScroll:!0});let r=window.getSelection();n&&(r.removeAllRanges(),r.addRange(n)),c=void 0;if(e==="italic"&&n&&!n.collapsed&&alpToggleItalic(i,n)){i.dispatchEvent(new Event("input"));return}e===`pointSize`?')
# Image relocation has explicit target paragraph and insertion position.
a=s.index('function alpMoveImage(){');b=s.index('function alpPrintLetters',a)
s=s[:a]+'''function alpMoveImage(){
 if(!s?.isConnected){r.notice("Wähle zuerst ein Bild aus.");return}const image=s,blocks=[...i.querySelectorAll("p,h1,h2,h3,h4,h5,h6,li")].filter(block=>block.textContent.trim()||block.contains(image));if(!blocks.length)return;
 const target=e("select",{"aria-label":"Zielabsatz"},...blocks.map((block,index)=>e("option",{value:index},(index+1)+" · "+block.textContent.trim().slice(0,100))));const current=blocks.findIndex(block=>block.contains(image));target.value=String(Math.max(0,current));
 const pos=e("select",{"aria-label":"Bildposition"},...[[ "start","Am Anfang des Absatzes (Textumfluss)"],["end","Am Ende des Absatzes"],["before","Eigener Absatz davor"],["after","Eigener Absatz danach"]].map(([value,label])=>e("option",{value},label)));
 const wrap=e("select",{"aria-label":"Textumfluss Bildposition"},...[[ "","Mit Text in Zeile"],["left","Quadrat – links"],["right","Quadrat – rechts"],["through-left","Transparent – links"],["through-right","Transparent – rechts"],["behind","Hinter den Text"],["front","Vor den Text"]].map(([value,label])=>e("option",{value},label)));wrap.value=image.dataset.alpWrap||image.style.cssFloat||"";
 r.show("Bild verschieben",e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();const block=blocks[Number(target.value)];if(!block?.isConnected||!image.isConnected)return;const old=image.closest("p");if(pos.value==="start")block.prepend(image);else if(pos.value==="end")block.append(image);else if(pos.value==="before")block.before(e("p",{},image));else block.after(e("p",{},image));if(old&&old!==block&&!old.textContent.trim()&&!old.querySelector("img,table,hr")&&old!==i)old.remove();alpImageWrap(image,wrap.value);r.close();i.dispatchEvent(new Event("input"));image.scrollIntoView({block:"center"})}},e("label",{},"Zielabsatz",target),e("label",{},"Position",pos),e("label",{},"Textumfluss",wrap),e("button",{type:"submit",class:"primary"},"Anwenden")));
}
'''+s[b:]
s=s.replace('["left","Links mit Textumfluss"],["right","Rechts mit Textumfluss"]','["left","Quadrat – links mit Textumfluss"],["right","Quadrat – rechts mit Textumfluss"]')
# A paginated read-only clone reuses same flow engine as print/PDF.
read=r'''function alpReadMode(){const prev=e("button",{type:"button","aria-label":"Vorherige Seite"},"‹"),next=e("button",{type:"button","aria-label":"Nächste Seite"},"›"),status=e("output",{"aria-live":"polite"},"Seite 1"),full=e("button",{type:"button","aria-label":"Vollbild"},"Vollbild"),viewport=e("div",{class:"alp-reader-viewport"}),stage=e("div",{class:"alp-reader-stage"},viewport),host=e("div",{class:"alp-reader",tabindex:0},e("div",{class:"alp-reader-toolbar"},prev,status,next,full),stage);const paper=e("article",{class:"paper alp-pdf-paper alp-reader-paper","aria-label":"Dokument in Leseansicht"});paper.innerHTML=G(i.innerHTML);alpRenderNotes(paper);alpRefreshFields(paper);alpLayoutPaper(paper,M);ut(paper,M.defaultFont);alpApplyPage(paper);const [w,h]=alpPaperDims(M);paper.style.width=w+"cm";paper.style.maxWidth="none";paper.style.margin="0";paper.style.border="0";paper.style.padding="var(--alp-margin-top) var(--alp-margin-right) var(--alp-margin-bottom) var(--alp-margin-left)";viewport.append(paper);let page=0,flow=null,scale=1;function paint(){if(!flow)return;page=Math.max(0,Math.min(flow.count-1,page));scale=Math.min(stage.clientWidth/flow.width,stage.clientHeight/flow.height,1.65);viewport.style.width=flow.width*scale+"px";viewport.style.height=flow.height*scale+"px";paper.style.transform="translateY("+(-page*flow.step*scale)+"px) scale("+scale+")";status.textContent="Seite "+(page+1)+" von "+flow.count;prev.disabled=page===0;next.disabled=page>=flow.count-1}function go(offset){page+=offset;paint()}prev.onclick=()=>go(-1);next.onclick=()=>go(1);full.onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else if(host.requestFullscreen)await host.requestFullscreen();else host.classList.toggle("alp-reader-expanded")}catch{host.classList.toggle("alp-reader-expanded")}paint()};host.addEventListener("keydown",ev=>{if(["ArrowRight","PageDown","ArrowLeft","PageUp","Home","End"].includes(ev.key)){ev.preventDefault();if(ev.key==="Home")page=0;else if(ev.key==="End")page=flow?.count-1||0;else page+=["ArrowRight","PageDown"].includes(ev.key)?1:-1;paint()}});r.show("Lesemodus",host,"alp-reader-dialog");host.focus();requestAnimationFrame(async()=>{await Promise.all([...paper.querySelectorAll("img")].map(img=>img.decode().catch(()=>{})));await document.fonts?.ready;if(!host.isConnected)return;flow=alpPageFlow(paper,M,null);paint();const observer=new ResizeObserver(()=>{if(!host.isConnected){observer.disconnect();return}paint()});observer.observe(stage);const cleanup=new MutationObserver(()=>{if(!host.isConnected){observer.disconnect();cleanup.disconnect()}});cleanup.observe(document.body,{childList:true,subtree:true})})}
'''
rep('Le=()=>r.show(h(`Lesemodus`),e(`div`,{class:`print-preview-stage`},Gt()),`print-preview-dialog`)','Le=()=>alpReadMode()')
rep('function alpMoveImage(){',read+'function alpMoveImage(){')
# Keep soft hyphens inside a scanned word, preserving source range lengths.
rep(r'''group.text.matchAll(/[\p{L}][\p{L}'’\-]{2,}/gu)){const word=m[0];''',r'''group.text.matchAll(/[\p{L}][\p{L}'’\-\u00ad]{2,}/gu)){const word=m[0].replace(/\u00ad/g,"");''')
rep('m.index+word.length>x.start&&m.index+word.length<=x.end','m.index+m[0].length>x.start&&m.index+m[0].length<=x.end')
rep('range.setEnd(b.node,m.index+word.length-b.start);','range.setEnd(b.node,m.index+m[0].length-b.start);')
rep('möglicherweise unbekannte Wörter. Eigennamen und zusammengesetzte Wörter können ebenfalls erscheinen.','möglicherweise unbekannte Wörter. Zusammensetzungen werden lokal geprüft; seltene Eigennamen können weiterhin erscheinen.')
# Worker compound detection, bounded recursion and cache: accepted parts must be
# dictionary entries, including standard German linking elements.
w=worker.read_text()
helper=r'''const compoundCache=new Map();
function alpCompound(checker,word){if(word.length<8||word.length>60||!/^[A-ZÄÖÜ][a-zäöüß-]+$/.test(word))return false;if(compoundCache.has(word))return compoundCache.get(word);const letters=word.toLocaleLowerCase("de"),cap=x=>x[0].toLocaleUpperCase("de")+x.slice(1),memo=new Map();const noun=x=>x.length>=3&&checker.check(cap(x)),component=x=>x.length>=4&&(noun(x)||checker.check(x));function split(offset,parts){const key=offset+":"+parts;if(memo.has(key))return memo.get(key);let ok=false;if(parts>0&&noun(letters.slice(offset)))ok=true;if(!ok&&parts<3)for(let end=offset+4;end<=letters.length-3&&!ok;end++){const stem=letters.slice(offset,end);if(!component(stem))continue;for(const link of ["","s","es","n","en","er","e","-"]){if(letters.startsWith(link,end)&&end+link.length<=letters.length-3&&split(end+link.length,parts+1)){ok=true;break}}}memo.set(key,ok);return ok}const ok=word.includes("-")?word.split("-").every(x=>component(x.toLowerCase())):split(0,0);if(compoundCache.size>10000)compoundCache.clear();compoundCache.set(word,ok);return ok}
'''
w=w.replace('self.onmessage=',helper+'self.onmessage=').replace('if(!checker.check(word))issues.push(word)','if(!checker.check(word)&&!alpCompound(checker,word))issues.push(word)')
worker.write_text(w)
# Keep paper style and navigation visual independent of the ribbon.
css.write_text(css.read_text()+'''
.alp-reader-dialog{width:min(96vw,1200px)!important;max-width:96vw!important}
.alp-reader{height:min(78vh,1000px);display:flex;flex-direction:column;background:#e6e9ed;border-radius:8px;overflow:hidden;outline:none}
.alp-reader-toolbar{display:flex;align-items:center;justify-content:center;gap:14px;padding:8px;background:#fff;border-bottom:1px solid #cbd5e1}
.alp-reader-toolbar button{min-width:40px;min-height:34px;border:1px solid #b7c8db;border-radius:6px;color:#164b78;background:#f8fafc;cursor:pointer}
.alp-reader-toolbar button:disabled{opacity:.42;cursor:default}
.alp-reader-toolbar output{min-width:116px;text-align:center;font-size:13px;font-weight:600}
.alp-reader-stage{flex:1;min-height:0;display:grid;place-items:center;overflow:hidden;padding:0 12px}
.alp-reader-viewport{position:relative;overflow:hidden;background:#fff;box-shadow:0 2px 12px #64748b45}
.alp-reader-paper{position:absolute!important;left:0;top:0;transform-origin:top left!important;min-height:var(--alp-flow-min-height)!important;overflow:visible!important;pointer-events:none}
.alp-reader:fullscreen,.alp-reader-expanded{height:100vh;width:100vw;border-radius:0}
.alp-reader-expanded{position:fixed;inset:0;z-index:10000}
''')
s=s.replace('`0.1.64`','`0.1.65`').replace('"Version 0.1.64"','"Version 0.1.65"')
js.write_text(s);doc.write_text(d)
renames={p.name:p.name.replace('-0164.','-0165.') for p in (js,css,doc)}
renames[worker.name]="proof-worker-0165.js"
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,doc,worker):p.rename(p.with_name(renames[p.name]))
# Cache-first immutable assets; network-first navigation with offline fallback.
# Keep two older release caches so existing tabs can complete pending lazy loads.
v=sw.read_text()
v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0165-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],v)
v=v.replace("cache.addAll(files.map(file => new Request(new URL(file, scope), { cache: 'reload' })))));","cache.addAll(files.map(file => new Request(new URL(file, scope), { cache: 'reload' })))) .then(() => self.skipWaiting()));")
v=v.replace("keys.filter(key => key.startsWith(prefix) && key !== cacheName)","keys.filter(key => key.startsWith(prefix) && key !== cacheName).slice(0,-2)")
v=v.replace("  if (known.has(key)) {","  if (request.mode === 'navigate' && key === index) {\n    event.respondWith(fetch(request, {cache:'no-cache'}).then(response => {if (!response.ok) throw Error('Navigation unavailable'); return response;}).catch(() => caches.open(cacheName).then(cache => cache.match(index))));\n    return;\n  }\n  if (known.has(key)) {")
v=v.replace("      .then(result => result || fetch(request)));\n  }","      .then(result => result || fetch(request)));\n  } else if (url.pathname.includes('/assets/')) {\n    event.respondWith(caches.match(request).then(result => result || fetch(request)));\n  }")
sw.write_text(v)
