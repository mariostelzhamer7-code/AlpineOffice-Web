from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0151.js'));css=next(assets.glob('index-*-0151.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
# Non-printing marks on a separate, non-editable layer; don't alter the document or any export.
rep('alpPage.prepend(alpPageLayers);let alpFlowPending=false,alpLastWidth=0;', '''alpPage.prepend(alpPageLayers);const alpMarksLayer=e("div",{class:"alp-marks-layer","aria-hidden":"true",hidden:true});alpPage.append(alpMarksLayer);let alpFlowPending=false,alpLastWidth=0;
function alpRenderMarks(){
 const enabled=i.hasAttribute("data-marks");alpMarksLayer.hidden=!enabled;if(!enabled){alpMarksLayer.replaceChildren();return}
 const pageRect=alpPage.getBoundingClientRect(),scale=pageRect.width/alpPage.offsetWidth||1,fragment=document.createDocumentFragment(),blockSelector="p,div,h1,h2,h3,h4,h5,h6,li,blockquote,td,th",skipSelector="[contenteditable=false], [data-alp-note-list]",range=document.createRange(),paperRect=i.getBoundingClientRect();let count=0;
 const css=node=>getComputedStyle(node.nodeType===1?node:node.parentElement||i);
 const visibleRect=r=>r&&Number.isFinite(r.left)&&r.height>0;
 function add(symbol,rect,node,center=false){if(!visibleRect(rect)||count>=7000)return;const st=css(node),size=Math.max(9,Math.min(96,parseFloat(st.fontSize)||12)),mark=e("span",{class:"alp-nonprinting-mark"+(center?" alp-mark-centered":""),"data-mark":symbol,style:"left:"+((center?(rect.left+rect.right)/2:rect.left)-pageRect.left)/scale+"px;top:"+((rect.top-pageRect.top)/scale)+"px;font-size:"+size+"px;line-height:"+(rect.height/scale)+"px;"},symbol);fragment.append(mark);count++}
 function fallback(node){const st=css(node),r=node===i?paperRect:node.getBoundingClientRect(),left=r.left+(parseFloat(st.paddingLeft)||0)*scale,top=r.top+(parseFloat(st.paddingTop)||0)*scale;return {left,right:left,top,height:Math.max(14,parseFloat(st.lineHeight)||parseFloat(st.fontSize)*1.2||16)*scale}}
 function caret(node,offset,end=true){try{range.setStart(node,offset);range.collapse(true);let r=range.getBoundingClientRect();if(visibleRect(r))return r;if(node.nodeType===3&&offset>0){range.setStart(node,offset-1);range.setEnd(node,offset);r=range.getBoundingClientRect();if(visibleRect(r)){const x=css(node).direction==="rtl"?r.left:r.right;return {left:x,right:x,top:r.top,height:r.height}}}}catch{}return null}
 function paragraph(block,items){if(count>=2500)return;const candidates=items||[...block.childNodes];let last=candidates.at(-1);while(last?.nodeType===1&&last.lastChild&&!last.matches("img,br,hr,table,[contenteditable=false]"))last=last.lastChild;let rect=null;if(last?.nodeType===3)rect=caret(last,last.length);else if(last?.nodeType===1&&last.tagName==="BR"){const p=last.parentNode,at=[...p.childNodes].indexOf(last);rect=caret(p,at)}else if(last?.nodeType===1){const b=last.getBoundingClientRect();if(visibleRect(b))rect={left:b.right,right:b.right,top:b.top,height:Math.min(b.height,parseFloat(css(block).lineHeight)*scale||18*scale)}}add("¶",rect||fallback(block),last||block)}
 // Normal browser paragraphs, DIV paragraphs created by Enter, and text inside table cells.
 for(const block of i.querySelectorAll(blockSelector)){if(block.closest(skipSelector)||block.querySelector(blockSelector))continue;paragraph(block)}
 // contenteditable also creates unwrapped root text; treat each contiguous inline run as a paragraph.
 let run=[];function flush(){if(run.length){paragraph(i,run);run=[]}}for(const node of i.childNodes){if(node.nodeType===1&&node.matches(blockSelector+",table,hr,[contenteditable=false]")){flush()}else if(node.nodeType===3||node.nodeType===1)run.push(node)}flush();if(!i.childNodes.length)paragraph(i,[]);
 const walk=document.createTreeWalker(i,NodeFilter.SHOW_TEXT,{acceptNode:node=>node.parentElement?.closest(skipSelector+",[data-writer-tab]")?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});let n;while(count<6500&&(n=walk.nextNode())){for(const m of n.data.matchAll(/[ \\u00a0\\t]/g)){if(count>=6500)break;try{range.setStart(n,m.index);range.setEnd(n,m.index+1);const rect=range.getBoundingClientRect();if(rect.width>.25)add(m[0]==="\\t"?"→":m[0]==="\\u00a0"?"°":"·",rect,n,true)}catch{}}}
 for(const node of i.querySelectorAll("[data-writer-tab],br")){if(node.closest(skipSelector))continue;if(node.tagName==="BR"&&(!node.nextSibling||node.nextSibling.nodeType===3&&!node.nextSibling.data.trim()))continue;const rect=node.getBoundingClientRect();if(node.matches("[data-writer-tab]"))add("→",rect,node,true);else add("↵",rect,node)}
 alpMarksLayer.replaceChildren(fragment)
}
''')
rep('if(result)o.textContent=a()+" · "+result.count+(result.count===1?" Seite":" Seiten");alpUpdateImageBox()','if(result)o.textContent=a()+" · "+result.count+(result.count===1?" Seite":" Seiten");alpUpdateImageBox();alpRenderMarks()')
rep('let z=t(h(`Absatzmarken und Tabulatoren`),()=>{let e=i.toggleAttribute(`data-marks`);z.setAttribute(`aria-pressed`,String(e))},{"aria-pressed":`false`}),','''let z=t(h(`Absatzmarken und Tabulatoren`),()=>{let enabled=i.toggleAttribute("data-marks");M.showFormattingMarks=enabled;z.setAttribute("aria-pressed",String(enabled));for(const control of alpMarkButtons)control.setAttribute("aria-pressed",String(enabled));r.change();alpScheduleFlow()},{"aria-pressed":String(M.showFormattingMarks===true)}),''')
rep('const alpHorizontalButtons=[],alpVerticalButtons=[];','''const alpHorizontalButtons=[],alpVerticalButtons=[],alpMarkButtons=[];if(M.showFormattingMarks===true)i.setAttribute("data-marks","");function alpMarksButton(){const button=alpToggle("Absatzmarken und Tabulatoren","¶",()=>i.hasAttribute("data-marks"),()=>z.click());alpMarkButtons.push(button);return button}''')
rep('C(`Absatzmarken`,alpToggle("Absatzmarken und Tabulatoren","¶",()=>i.hasAttribute("data-marks"),()=>{z.click();$e.setAttribute("aria-pressed",z.getAttribute("aria-pressed"))}))','C(`Absatzmarken`,alpMarksButton())')
# Keep both ribbon buttons synchronized, including via the keyboard shortcut.
rep('$e.setAttribute(`aria-pressed`,z.getAttribute(`aria-pressed`));let et=', '''$e.setAttribute(`aria-pressed`,z.getAttribute(`aria-pressed`));i.addEventListener("keydown",ev=>{if((ev.ctrlKey||ev.metaKey)&&ev.shiftKey&&(ev.code==="Digit8"||ev.key==="8"||ev.key==="*")){ev.preventDefault();z.click();$e.setAttribute("aria-pressed",z.getAttribute("aria-pressed"))}});let et=''')
rep('()=>z.click());alpMarkButtons.push(button);','()=>{z.click();$e.setAttribute("aria-pressed",z.getAttribute("aria-pressed"))});alpMarkButtons.push(button);')
# Adaptive ribbon. Fit actual groups to current window width; cap the scale by available height.
rep('function k(){if(!y)return;o.hidden=T!==`always`&&!E,_.hidden=T===`focus`,O.textContent=o.hidden?`⋯`:`⌄`;let e=o.querySelector(`[data-group="Ausgabe"]`);(o.hidden?x:e||o).append(O)}', '''let alpFitPending=false,alpLastRibbonWidth=0,alpLastRibbonHeight=0,alpRibbonObserver=null;
function alpFitRibbon(){if(!y||alpFitPending)return;alpFitPending=true;requestAnimationFrame(()=>{alpFitPending=false;if(!o.isConnected)return;if(!alpRibbonObserver){alpRibbonObserver=new ResizeObserver(()=>{if(!o.isConnected){alpRibbonObserver.disconnect();return}const w=o.clientWidth,h=window.innerHeight;if(w!==alpLastRibbonWidth||h!==alpLastRibbonHeight)alpFitRibbon()});alpRibbonObserver.observe(o);alpRibbonObserver.observe(x)}const available=o.clientWidth||x.clientWidth;if(!available)return;alpLastRibbonWidth=o.clientWidth;alpLastRibbonHeight=window.innerHeight;const workspace=o.closest(".workspace");workspace?.style.setProperty("--alp-tab-scale",String(Math.max(.76,Math.min(1.33,available/1220))));if(o.hidden||o.dataset.writerTab==="Datei")return;
 // Start from natural unscaled dimensions so that repeated resize never compounds scaling.
 o.style.setProperty("--alp-ribbon-scale","1");const groups=[...o.children].filter(el=>el.matches(".writer-group,.writer-ribbon-display")&&!el.hidden);if(!groups.length)return;const base=o.getBoundingClientRect(),computed=getComputedStyle(o),pad=(parseFloat(computed.paddingLeft)||0)+(parseFloat(computed.paddingRight)||0),gap=(parseFloat(computed.columnGap)||0)*Math.max(0,groups.length-1),natural=groups.reduce((sum,el)=>sum+el.getBoundingClientRect().width,0),height=Math.max(1,...groups.map(el=>el.getBoundingClientRect().height)),heightLimit=Math.max(90,Math.min(190,window.innerHeight*.19));if(!natural)return;const fit=(available-pad-gap-5)/natural,limit=heightLimit/height,minimum=available<740?.78:.62,scale=Math.max(minimum,Math.min(1.65,fit,limit));o.style.setProperty("--alp-ribbon-scale",String(Math.floor(scale*1000)/1000));o.dataset.alpFit=String(Math.floor(scale*1000)/1000);o.scrollLeft=0;
})}
function k(){if(!y)return;o.hidden=T!==`always`&&!E,_.hidden=T===`focus`,O.textContent=o.hidden?`⋯`:`⌄`;let e=o.querySelector(`[data-group="Ausgabe"]`);(o.hidden?x:e||o).append(O);alpFitRibbon()}''')
# Window-height-only resize and browser zoom changes.
rep('alpRibbonObserver.observe(x)}const available','alpRibbonObserver.observe(x);const onResize=()=>{if(!o.isConnected){window.removeEventListener("resize",onResize);return}alpFitRibbon()};window.addEventListener("resize",onResize)}const available')
s=s.replace('`0.1.51`','`0.1.52`').replace('"Version 0.1.51"','"Version 0.1.52"');js.write_text(s)
css.write_text(css.read_text()+'''
@media screen{
 .suite-writer .writer-toolbar:not([data-writer-tab="Datei"]){display:flex;flex-wrap:nowrap!important;align-items:stretch;justify-content:flex-start;gap:0;max-width:100%;min-width:0;overflow-x:auto;overflow-y:hidden;scrollbar-width:thin}
 .suite-writer .writer-toolbar:not([data-writer-tab="Datei"])[hidden]{display:none}
 .suite-writer .writer-toolbar:not([data-writer-tab="Datei"])>.writer-group,.suite-writer .writer-toolbar:not([data-writer-tab="Datei"])>.writer-ribbon-display{zoom:var(--alp-ribbon-scale,1);flex:0 0 auto!important;min-inline-size:0;max-inline-size:none}
 .suite-writer .writer-toolbar[data-writer-tab="Start"]{justify-content:space-between}
 .suite-writer .ribbon-tabs>button{zoom:var(--alp-tab-scale,1);white-space:nowrap;flex:none}
 .paper[data-marks] :is(p,h1,h2,h3,h4,h5,h6,li)::after,.paper[data-marks] [data-writer-tab]::after{content:none!important}
 .paper[data-marks]:empty::before{content:none}
 .alp-marks-layer{position:absolute;inset:0;z-index:3;pointer-events:none;user-select:none;overflow:clip}
 .alp-marks-layer[hidden]{display:none}
 .alp-nonprinting-mark{position:absolute;display:block;font-family:Arial,sans-serif;font-weight:400;color:#2370a4;white-space:nowrap;pointer-events:none;user-select:none}
 .alp-mark-centered{transform:translateX(-50%)}
}
@media print{.alp-marks-layer{display:none!important}.paper[data-marks] :is(p,h1,h2,h3,h4,h5,h6,li)::after,.paper[data-marks] [data-writer-tab]::after{content:none!important}}
''')
renames={p.name:p.name.replace('-0151.','-0152.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0152-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],sw.read_text()))
