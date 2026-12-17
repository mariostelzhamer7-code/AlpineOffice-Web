from pathlib import Path
import sys,re,hashlib,json
root=Path(sys.argv[1]);assets=root/'assets';js,=assets.glob('index-*-0133.js');css,=assets.glob('index-*-0133.css');docx,=assets.glob('writer-docx-*.js');merge,=assets.glob('writer-merge-*.js');sw=root/'sw.js';html=root/'index.html'
s=js.read_text();d=docx.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
def dr(a,b):
 global d
 assert d.count(a)==1,(a,d.count(a));d=d.replace(a,b)
# Restore sizing and effects from DrawingML, which Mammoth intentionally does not import.
dr(' const tables=l_(xml,"tbl"),htmlTables=', ''' const drawingNS="http://schemas.openxmlformats.org/drawingml/2006/main",wpNS="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",picNS="http://schemas.openxmlformats.org/drawingml/2006/picture";
 const drawingPictures=l_(xml,"drawing").filter(node=>node.getElementsByTagNameNS(picNS,"pic").length),images=[...fragment.querySelectorAll("img")];
 if(drawingPictures.length===images.length)for(let idx=0;idx<images.length;idx++){
  const source=drawingPictures[idx],img=images[idx],extent=source.getElementsByTagNameNS(wpNS,"extent")[0],prop=source.getElementsByTagNameNS(picNS,"spPr")[0];
  const w=Number(extent?.getAttribute("cx"))/360000,h=Number(extent?.getAttribute("cy"))/360000;
  if(w>0&&w<=100&&h>0&&h<=100){img.style.width=w.toFixed(3)+"cm";img.style.height=h.toFixed(3)+"cm"}
  if(prop){const geo=prop.getElementsByTagNameNS(drawingNS,"prstGeom")[0],line=[...prop.children].find(n=>n.namespaceURI===drawingNS&&n.localName==="ln");
   if(prop.getElementsByTagNameNS(drawingNS,"outerShdw").length)img.dataset.alpImageStyle="shadow";
   else if(geo?.getAttribute("prst")==="roundRect")img.dataset.alpImageStyle="rounded";
   else if(line&&line.getElementsByTagNameNS(drawingNS,"solidFill").length)img.dataset.alpImageStyle="frame";
  }
  const docPr=source.getElementsByTagNameNS(wpNS,"docPr")[0];if(docPr?.getAttribute("descr"))img.alt=docPr.getAttribute("descr");
 }
 const tables=l_(xml,"tbl"),htmlTables=''')
# Preserve author field in footer instead of importing it as static text.
dr('return c?l_(c_(await c.async(`string`)),`t`).map(e=>e.textContent).join(``).slice(0,160):``','''if(!c)return "";const band=c_(await c.async("string")),text=l_(band,"t").map(n=>n.textContent).join("").slice(0,160);
 if(r==="footer"&&l_(band,"instrText").length===1&&/^AUTHOR(?:\\s|$)/i.test(l_(band,"instrText")[0].textContent.trim())){
  let inField=false,plain="";for(const run of l_(band,"r")){const field=l_(run,"fldChar")[0]?.getAttributeNS(i_,"fldCharType");if(field==="begin")inField=true;if(!inField)plain+=l_(run,"t").map(n=>n.textContent).join("");if(field==="end")inField=false}
  return {text:plain.slice(0,160),author:true}
 }return text''')
dr('[p.header,p.footer]=await Promise.all([`header`,`footer`].map(n=>u_(t,e,d,n)))','[p.header,p.footer]=await Promise.all([`header`,`footer`].map(n=>u_(t,e,d,n)));if(p.footer&&typeof p.footer==="object"){p.alpFooterAuthor=p.footer.author;p.footer=p.footer.text}')
# Generic customizable address block. Use soft line breaks, not separate paragraphs.
a=s.index('function alpMergePattern(greeting){');b=s.index('function alpCheckText(){',a)
s=s[:a]+'''function alpMergePattern(greeting){
 if(!Ue.list?.columns?.length){We("recipients");return}
 const range=U(),columns=Ue.list.columns;
 if(greeting){const fields=e("div",{class:"writer-choice-list"},columns.map(name=>e("label",{},e("input",{type:"checkbox",value:name}),name)));r.show("Grußzeile",e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();const selected=[...fields.querySelectorAll("input:checked")].map(el=>"{{"+el.value+"}}");if(!selected.length)return;r.close();p("insertText","Guten Tag "+selected.join(" ")+",",range)}},fields,e("button",{type:"submit",class:"primary"},"Einfügen")));return}
 const normalized=name=>name.normalize("NFD").replace(/[\\u0300-\\u036f]/g,"").toLowerCase().replace(/ß/g,"ss").replace(/[^a-z0-9]/g,""),field=(...names)=>{const found=columns.find(x=>names.includes(normalized(x)));return found?"{{"+found+"}}":""};
 const lines=[field("anrede","salutation","title"),[field("vorname","firstname","givenname"),field("name","nachname","lastname","surname","familyname")].filter(Boolean).join(" "),field("strasse","strase","street","adresse","address"),[field("plz","postleitzahl","zip","postalcode","postcode"),field("ort","stadt","city","town")].filter(Boolean).join(" "),field("land","country")].filter(Boolean);
 const editor=e("textarea",{"aria-label":"Adressblock-Vorlage",rows:6,value:(lines.length?lines:columns.map(name=>"{{"+name+"}}")).join("\\n")});editor.value=(lines.length?lines:columns.map(name=>"{{"+name+"}}")).join("\\n");
 const choices=e("select",{"aria-label":"Verfügbare Seriendruckfelder"},columns.map(name=>e("option",{value:name},name)));
 r.show("Adressblock",e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();const rows=editor.value.split(/\\r?\\n/).filter(x=>x.trim());if(!rows.length)return;const block=(range.startContainer.nodeType===1?range.startContainer:range.startContainer.parentElement).closest("p,div,h1,h2,h3,h4,h5,h6");const blank=block&&block!==i&&!block.textContent.trim()&&!block.querySelector("img,table");const escaped=rows.map(line=>{const span=document.createElement("span");span.textContent=line;return span.innerHTML}).join("<br>");r.close();p("insertHTML",escaped,range);if(blank&&block.isConnected){block.style.marginTop="0pt";block.style.marginBottom="4pt";block.style.lineHeight="1.15";block.style.textAlign="left";i.dispatchEvent(new Event("input"))}}},e("label",{},"Adresszeilen (eine Zeile pro Zeilenumbruch)",editor),choices,e("button",{type:"button",onclick:()=>{const start=editor.selectionStart,end=editor.selectionEnd;editor.setRangeText("{{"+choices.value+"}}",start,end,"end");editor.focus()}},"Feld ergänzen"),e("button",{type:"submit",class:"primary"},"Einfügen")));
}
'''+s[b:]
# On PDF, retain visual fidelity and add selectable/searchable text for Latin characters.
rep('const library=await dn(),pdf=await library.PDFDocument.create();','const library=await dn(),pdf=await library.PDFDocument.create(),searchFont=await pdf.embedFont(library.StandardFonts.Helvetica);')
rep('out.drawImage(image,{x:0,y:0,width:out.getWidth(),height:out.getHeight()});canvas.width=1;','''out.drawImage(image,{x:0,y:0,width:out.getWidth(),height:out.getHeight()});
 const ratio=out.getWidth()/flow.width,encodable=text=>[...text].filter(ch=>{try{searchFont.encodeText(ch);return true}catch{return false}}).join("");
 for(const run of runs){const baseline=run.y+run.h/2+run.size*.34;if(baseline<start||baseline>=start+flow.height)continue;const text=encodable(run.text);if(text.trim())out.drawText(text,{x:run.x*ratio,y:out.getHeight()-(baseline-start)*ratio,size:Math.max(1,run.size*ratio),font:searchFont,opacity:0})}
 const band=(text,x,y)=>{const clean=encodable(text||"");if(clean.trim())out.drawText(clean,{x:x*ratio,y:out.getHeight()-y*ratio,size:12*ratio,font:searchFont,opacity:0})};band(data.header,x,Math.max(15,flow.top*.65));band(footer,x,flow.height-Math.max(12,flow.bottom*.35));
 canvas.width=1;''')
rep('PDF gespeichert. Für durchsuchbaren Text und exakte Druckformatierung verwende Drucken / PDF.','PDF gespeichert. Durchsuchbarer Text für lateinische Schrift; für exakte Druckformatierung verwende Drucken / PDF.')
rep('PDF-Datei direkt speichern (Bildlayout)','PDF-Datei direkt speichern (durchsuchbar)')
# Fix repeated page count when root is filled with a single long text; for normal blocks no change.
s=s.replace('`0.1.33`','`0.1.34`').replace('"Version 0.1.33"','"Version 0.1.34"')
js.write_text(s);docx.write_text(d)
css.write_text(css.read_text()+'\n.writer-bands-form textarea{width:100%;min-height:8rem;font:inherit;resize:vertical}\n')
renames={p.name:p.name.replace('-0133.','-0134.') if '-0133.' in p.name else p.name.replace('-0132.','-0134.') for p in (js,css,docx,merge)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,docx,merge):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0134-"+hashlib.sha256((s+d).encode()).hexdigest()[:10]+m[2],sw.read_text()))
assert all((root/p).is_file() for p in json.loads(re.search(r"const files = (\[.*?\]);",sw.read_text()).group(1)))
