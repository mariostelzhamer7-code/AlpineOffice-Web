from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0143.js'));css=next(assets.glob('index-*-0143.css'));docx=next(assets.glob('writer-docx-*-0143.js'));sw=root/'sw.js';html=root/'index.html';s=js.read_text();d=docx.read_text()
def dr(a,b):
 global d
 assert d.count(a)==1,(a,d.count(a))
 d=d.replace(a,b)
native=Path(__file__).with_name('native-0144.js').read_text()
dr('async function alpApplyPictureEffects(blob,docs){',native+'\nasync function alpApplyPictureEffects(blob,docs){')
dr('zip.file("word/document.xml",new XMLSerializer().serializeToString(xml));return zip.generateAsync({type:"blob",mimeType:"application/vnd.openxmlformats-officedocument.wordprocessingml.document"});','await alpNativeGraphics(zip,xml);zip.file("word/document.xml",new XMLSerializer().serializeToString(xml));return zip.generateAsync({type:"blob",mimeType:"application/vnd.openxmlformats-officedocument.wordprocessingml.document"});')
# Use our own picture fallback for Alpine round-trip, retaining native Word objects in actual exported package.
dr('let a=await y.default.convertToHtml({arrayBuffer:e}', '''const alternate=[...i.getElementsByTagNameNS("http://schemas.openxmlformats.org/markup-compatibility/2006","AlternateContent")];let normalized=false;for(const item of alternate){const fallback=[...item.children].find(n=>n.localName==="Fallback"),prop=fallback?.getElementsByTagNameNS("http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing","docPr")[0];if(prop?.getAttribute("name")?.startsWith("AlpineGraphic:")){item.replaceWith(...fallback.childNodes);normalized=true}}if(normalized){t.file("word/document.xml",new XMLSerializer().serializeToString(i));e=await t.generateAsync({type:"arraybuffer"})}let a=await y.default.convertToHtml({arrayBuffer:e}''')
s=s.replace('`0.1.43`','`0.1.44`').replace('"Version 0.1.43"','"Version 0.1.44"');js.write_text(s);docx.write_text(d)
renames={p.name:p.name.replace('-0143.','-0144.') for p in (js,css,docx)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,docx):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0144-"+hashlib.sha256((s+d).encode()).hexdigest()[:10]+m[2],sw.read_text()))
