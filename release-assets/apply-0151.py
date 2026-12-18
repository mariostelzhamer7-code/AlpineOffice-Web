from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0150.js'));css=next(assets.glob('index-*-0150.css'));sw=root/'sw.js';html=root/'index.html';odt=assets/'odt-0150.js';s=js.read_text();o=odt.read_text()
def rep(a,b):
 global o
 assert o.count(a)==1,(a,o.count(a))
 o=o.replace(a,b)
# Recover native ODT graphic styles (as-char, floating left/right, transparent wrap).
rep('const el=make(tag);const page=apply(el,styleName);','''if(l==="span"){let name=styleName;for(let j=0;j<20&&name;j++){const st=map.get(name);if(!st)break;const pos=attr(child(st,"style","text-properties"),"style","text-position");if(pos.startsWith("super")||/^\\d/.test(pos)&&parseFloat(pos)>0){tag="sup";break}if(pos.startsWith("sub")||pos.startsWith("-")&&parseFloat(pos)<0){tag="sub";break}name=attr(st,"style","parent-style-name")}}const el=make(tag);const page=apply(el,styleName);''')
rep('if(v>=.1&&v<=40)img.style[side]=v+"cm"}parent.append(img);return}', '''if(v>=.1&&v<=40)img.style[side]=v+"cm"}const graphic=child(map.get(attr(node,"draw","style-name")),"style","graphic-properties"),anchor=attr(node,"text","anchor-type"),wrap=attr(graphic,"style","wrap"),position=attr(graphic,"style","horizontal-pos"),x=cm(attr(node,"svg","x"));if(anchor!=="as-char"&&["parallel","dynamic","left","right"].includes(wrap)){const side=position==="left"?"left":position==="right"?"right":Number.isFinite(x)&&x<5?"left":"right";img.style.cssFloat=side;if(attr(graphic,"style","wrap-contour")==="true")img.dataset.alpWrap="through-"+side}parent.append(img);return}''')
rep('const file="Pictures/alpine-"+(media.length+1)+"."+m[1];','const file="Pictures/alpine-"+(media.length+1)+"."+m[1];')
rep('return \'<draw:frame draw:name="\'+esc(n.alt||"Bild")+\'" text:anchor-type="as-char" svg:width="\'+width+\'cm" svg:height="\'+height+\'cm"><draw:image','''const side=n.style.cssFloat,contour=n.dataset.alpWrap?.startsWith("through-"),floating=["left","right"].includes(side);let graphic="";if(floating){const name="AlpGraphic"+(++serial);styles.push('<style:style style:name="'+name+'" style:family="graphic"><style:graphic-properties style:wrap="parallel" style:wrap-contour="'+(contour?"true":"false")+'" style:horizontal-pos="'+side+'" style:horizontal-rel="paragraph" style:vertical-pos="top" style:vertical-rel="paragraph" fo:margin-left="0.15cm" fo:margin-right="0.15cm"/></style:style>');graphic=' draw:style-name="'+name+'"'}return '<draw:frame draw:name="'+esc(n.alt||"Bild")+'"'+graphic+' text:anchor-type="'+(floating?"paragraph":"as-char")+'" svg:width="'+width+'cm" svg:height="'+height+'cm"><draw:image''')
# Keep template functions visible only when applicable and give menu a clearer label.
s=s.replace('alpButton("Einfache Formel"','alpButton("Formel einfügen"')
s=s.replace('`0.1.50`','`0.1.51`').replace('"Version 0.1.50"','"Version 0.1.51"');js.write_text(s);odt.write_text(o)
css.write_text(css.read_text()+'''\n.writer-bands-form label[hidden]{display:none!important}\n''')
renames={p.name:p.name.replace('-0150.','-0151.') for p in (js,css,odt)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,odt):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0151-"+hashlib.sha256((s+o).encode()).hexdigest()[:10]+m[2],sw.read_text()))
