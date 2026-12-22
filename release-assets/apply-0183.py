import sys,re,hashlib
from pathlib import Path
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0182.js'));css=next(assets.glob('index-*-0182.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b,1)
# A soft line break is a real text boundary, not a concatenation of the surrounding words.
replace('const result=[],walk=document.createTreeWalker(i,NodeFilter.SHOW_TEXT,{acceptNode:node=>node.parentElement.closest("[contenteditable=false]")?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});let nodes=[];while(walk.nextNode())nodes.push(walk.currentNode);',
'const result=[],walk=document.createTreeWalker(i,NodeFilter.SHOW_TEXT|NodeFilter.SHOW_ELEMENT,{acceptNode:node=>{const el=node.nodeType===3?node.parentElement:node;if(el.closest("[contenteditable=false]"))return NodeFilter.FILTER_REJECT;return node.nodeType===3||node.nodeName==="BR"?NodeFilter.FILTER_ACCEPT:NodeFilter.FILTER_SKIP}});let nodes=[];while(walk.nextNode())nodes.push(walk.currentNode);')
replace('const runs=[];let last=null;for(const node of nodes){const block=node.parentElement.closest("p,div,h1,h2,h3,h4,h5,h6,li,td,th,blockquote")||i;',
'const runs=[];let last=null;for(const node of nodes){if(node.nodeName==="BR"){last=null;continue}const block=node.parentElement.closest("p,div,h1,h2,h3,h4,h5,h6,li,td,th,blockquote")||i;')
# Additional conservative proofreading hints for fixed expressions.
replace('"des weiteren":"des Weiteren"};','"des weiteren":"des Weiteren","im allgemeinen":"im Allgemeinen","in der regel":"in der Regel","unter umständen":"unter Umständen","auf grund dessen":"aufgrund dessen","im übrigen":"im Übrigen","im gegenteil":"im Gegenteil","zu guter letzt":"zu guter Letzt"};')
# Transfer the complete custom image outline, not only its style identifier.
replace('S={image:true,source:image,style:image.dataset.alpImageStyle||""}', 'S={image:true,source:image,style:image.dataset.alpImageStyle||"",borderColor:image.dataset.alpImageBorderColor||"#34475c",borderWidth:Number(image.dataset.alpImageBorderWidth)||1.5}')
replace('if(S.style)target.dataset.alpImageStyle=S.style;else delete target.dataset.alpImageStyle;S=void 0;', 'delete target.dataset.alpImageBorderColor;delete target.dataset.alpImageBorderWidth;target.style.removeProperty("--alp-image-border-color");target.style.removeProperty("--alp-image-border-width");if(S.style==="frame")alpSetImageBorder(target,S.borderColor,S.borderWidth);else if(S.style)target.dataset.alpImageStyle=S.style;else delete target.dataset.alpImageStyle;S=void 0;')
s=s.replace('`0.1.82`','`0.1.83`').replace('"Version 0.1.82"','"Version 0.1.83"')
js.write_text(s)
# Preserve screen design, improve keyboard focus and compact dialog behavior on small viewports.
css.write_text(css.read_text()+'''
@media screen{
 .suite-writer :is(.writer-toolbar,.writer-ribbon-tabs,.doc-tabs,.statusbar) :is(button,select,input):focus-visible{outline:2px solid var(--module,#1260a9);outline-offset:-2px}
 dialog[open] :is(button,select,input,textarea):focus-visible{outline:2px solid #1976c8;outline-offset:2px}
}
@media screen and (max-width:600px){
 dialog[open]{max-width:calc(100vw - 20px)!important;max-height:calc(100dvh - 24px);overscroll-behavior:contain}
 dialog[open] :is(.alp-review-panel,.alp-proof-results,.alp-layout-fields,.alp-feature-list){min-width:0;overflow-wrap:anywhere}
 dialog[open] .alp-proof-actions{flex-wrap:wrap}
}
''')
renames={js.name:js.name.replace('-0182.','-0183.'),css.name:css.name.replace('-0182.','-0183.')}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-polish-0183-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
