from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0146.js'));css=next(assets.glob('index-*-0146.css'));docx=next(assets.glob('writer-docx-*-0146.js'));sw=root/'sw.js';html=root/'index.html';s=js.read_text();d=docx.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
def dr(a,b):
 global d
 assert d.count(a)==1,(a,d.count(a))
 d=d.replace(a,b)
# Editable left tab stop per paragraph, exported as native Word tab stop.
rep('const cell=/^(TD|TH)$/.test(e.tagName),','const tabStop=/^(P|DIV|H[1-6]|LI|BLOCKQUOTE)$/.test(e.tagName)&&Number(e.dataset.alpTabstop)>=.2&&Number(e.dataset.alpTabstop)<=20?Number(e.dataset.alpTabstop):0;const cell=/^(TD|TH)$/.test(e.tagName),')
rep('formula&&(e.dataset.alpFormula=formula),','formula&&(e.dataset.alpFormula=formula),tabStop&&(e.dataset.alpTabstop=String(tabStop),e.style.tabSize=tabStop+"cm"),')
rep('function alpTableRows(table){','''function alpTabStops(){const selection=V();if(!selection){r.notice("Wähle einen Absatz aus.");return}let blocks=[...i.querySelectorAll("p,div,h1,h2,h3,h4,h5,h6,li,blockquote")].filter(node=>!node.closest("[contenteditable=false]")&&selection.intersectsNode(node)&&!node.querySelector("p,div,h1,h2,h3,h4,h5,h6,li,blockquote"));if(!blocks.length){r.notice("Wähle einen Textabsatz.");return}const value=e("input",{type:"number",min:.2,max:20,step:.1,value:Number(blocks[0].dataset.alpTabstop)||3,"aria-label":"Tabstopp (cm)"});r.show("Tabstopps",e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();for(const block of blocks){block.dataset.alpTabstop=String(value.valueAsNumber);block.style.tabSize=value.valueAsNumber+"cm"}i.dispatchEvent(new Event("input"));r.close()}},e("label",{},"Linksbündiger Tabstopp (cm)",value),e("small",{},"Gilt für die ausgewählten Absätze. Vorhandene Tabulatorzeichen bleiben erhalten."),e("button",{type:"submit",class:"primary"},"Anwenden"),e("button",{type:"button",onclick:()=>{for(const block of blocks){delete block.dataset.alpTabstop;block.style.removeProperty("tab-size")}i.dispatchEvent(new Event("input"));r.close()}},"Tabstopp entfernen")))}
function alpTableRows(table){''')
rep('alpButton("Tabulator einfügen","⇥",Fe),','alpButton("Tabulator einfügen","⇥",Fe),alpButton("Tabstopps","⇥",alpTabStops),')
dr('let e=a.style.textAlign,r=o(a);n.push(new Vo({...m(a),','let e=a.style.textAlign,r=o(a),tab=Number(a.dataset.alpTabstop);n.push(new Vo({...m(a),tabStops:tab>=.2&&tab<=20?[{type:"left",position:Math.round(tab*1440/2.54)}]:void 0,')
dr('const sp=child(pr,"spacing"),ind=child(pr,"ind");','const tab=[...child(pr,"tabs")?.children||[]].find(t=>attr(t)==="left"),tabCm=Number(attr(tab,"pos"))*2.54/1440;if(tabCm>=.2&&tabCm<=20){el.dataset.alpTabstop=String(Math.round(tabCm*100)/100);el.style.tabSize=el.dataset.alpTabstop+"cm"}const sp=child(pr,"spacing"),ind=child(pr,"ind");')
# Transparent wrap for PNG images (CSS alpha contour + Word through wrap polygon).
rep('function alpImageWrap(image,mode){image.style.cssFloat=["left","right"].includes(mode)?mode:"";if(["behind","front"].includes(mode))','function alpImageWrap(image,mode){image.style.cssFloat=["left","right"].includes(mode)?mode:mode==="through-left"?"left":mode==="through-right"?"right":"";image.style.removeProperty("shape-outside");if(["through-left","through-right"].includes(mode)){image.dataset.alpWrap=mode;if(Xt(image.src))image.style.shapeOutside=\'url("\'+image.src+\'")\';image.style.removeProperty("left");image.style.removeProperty("top")}else if(["behind","front"].includes(mode))')
# same wrap choices occur twice, both update intentionally
choices='["right","Rechts mit Textumfluss"],["behind","Hinter den Text"]'
assert s.count(choices)==2,s.count(choices)
s=s.replace(choices,'["right","Rechts mit Textumfluss"],["through-left","Transparent – links"],["through-right","Transparent – rechts"],["behind","Hinter den Text"]')
rep('const imageWrap=e.tagName==="IMG"&&["behind","front"].includes(e.dataset.alpWrap)','const imageWrap=e.tagName==="IMG"&&["behind","front","through-left","through-right"].includes(e.dataset.alpWrap)')
rep('if(imageWrap){e.dataset.alpWrap=imageWrap;e.style.left=alpImageOffset(imageX)?imageX:"0cm";e.style.top=alpImageOffset(imageY)?imageY:"0cm"}','if(imageWrap){if(imageWrap.startsWith("through-"))alpImageWrap(e,imageWrap);else{e.dataset.alpWrap=imageWrap;e.style.left=alpImageOffset(imageX)?imageX:"0cm";e.style.top=alpImageOffset(imageY)?imageY:"0cm"}}')
dr('wrap:{type:Pr.SQUARE,margins:{left:114300,right:114300}}','wrap:{type:["through-left","through-right"].includes(e.dataset.alpWrap)?Pr.THROUGH:Pr.SQUARE,margins:{left:114300,right:114300}}')
# Restore square and through float position from native Word anchors (previously only behind/front).
dr('const docPr=source.getElementsByTagNameNS(wpNS,"docPr")[0];', '''if(anchor&&!anchor.getElementsByTagNameNS(wpNS,"wrapNone").length){const wrap=anchor.getElementsByTagNameNS(wpNS,"wrapThrough")[0],square=anchor.getElementsByTagNameNS(wpNS,"wrapSquare")[0],align=anchor.getElementsByTagNameNS(wpNS,"align")[0]?.textContent;if((wrap||square)&&["left","right"].includes(align)){img.style.cssFloat=align;if(wrap)img.dataset.alpWrap="through-"+align}}const docPr=source.getElementsByTagNameNS(wpNS,"docPr")[0];''')
s=s.replace('`0.1.46`','`0.1.47`').replace('"Version 0.1.46"','"Version 0.1.47"');js.write_text(s);docx.write_text(d)
css.write_text(css.read_text()+'''\n.paper [data-alp-tabstop]{white-space:pre-wrap}.paper [data-alp-tabstop] [data-writer-tab]{tab-size:inherit;white-space:pre}.paper img[data-alp-wrap^="through-"]{shape-image-threshold:.15;shape-margin:4px}\n''')
renames={p.name:p.name.replace('-0146.','-0147.') for p in (js,css,docx)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,docx):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0147-"+hashlib.sha256((s+d).encode()).hexdigest()[:10]+m[2],sw.read_text()))
