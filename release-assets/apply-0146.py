from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0145.js'));css=next(assets.glob('index-*-0145.css'));docx=next(assets.glob('writer-docx-*-0145.js'));sw=root/'sw.js';html=root/'index.html';s=js.read_text();d=docx.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
def dr(a,b):
 global d
 assert d.count(a)==1,(a,d.count(a))
 d=d.replace(a,b)
# Read revisions in current/accepted view of a copy, never modify the input file.
dr('if([`ins`,`del`,`moveFrom`,`moveTo`,`rPrChange`,`pPrChange`].some(e=>l_(i,e).length))throw Error(h(`Dieses DOCX enthält Änderungsmarkierungen. Bitte Änderungen vor dem Import in Word oder LibreOffice annehmen oder ablehnen.`));',r'''const revisionKinds=["ins","del","moveFrom","moveTo","rPrChange","pPrChange","tblPrChange","trPrChange","tcPrChange","sectPrChange"],revisionCount=revisionKinds.reduce((sum,key)=>sum+l_(i,key).length,0);if(revisionCount){for(const key of ["del","moveFrom","rPrChange","pPrChange","tblPrChange","trPrChange","tcPrChange","sectPrChange"])for(const node of l_(i,key))node.remove();for(const key of ["ins","moveTo"])for(const node of l_(i,key))node.replaceWith(...node.childNodes);t.file("word/document.xml",new XMLSerializer().serializeToString(i));e=await t.generateAsync({type:"arraybuffer"})}''')
dr('let d=sections[0],p={html:o.innerHTML,writerStyles:importedStyles};','let d=sections[0],p={html:o.innerHTML,writerStyles:importedStyles,...(revisionCount?{alpImportedRevisions:revisionCount}:{})};')
rep('Z(h(`DOCX als Kopie importiert. Komplexe Formatierungen können abweichen.`))','Z(r.alpImportedRevisions?"Word-Datei als Kopie mit angenommenen Änderungen geöffnet ("+r.alpImportedRevisions+" Markierungen). Originaldatei bleibt unverändert.":h(`DOCX als Kopie importiert. Komplexe Formatierungen können abweichen.`))')
# Export native revision marks for text replacements in existing paragraphs. Reject structural changes explicitly.
dr('function C_(e,t){return S_([{data:e,html:t}])}',r'''async function alpRevisionDocx(data,html){if(!data.review?.original)throw Error("Aktiviere zuerst Änderungen erfassen.");const before=data.review.original,old=await C_({...data,...before},before.html||""),current=await C_(data,html),oldZip=await v.default.loadAsync(await old.arrayBuffer()),zip=await v.default.loadAsync(await current.arrayBuffer()),oldXml=c_(await oldZip.file("word/document.xml").async("string")),xml=c_(await zip.file("word/document.xml").async("string")),paragraphs=doc=>l_(doc,"p"),a=paragraphs(oldXml),b=paragraphs(xml),plain=p=>l_(p,"t").map(n=>n.textContent).join(""),simple=p=>[...p.children].every(n=>["pPr","r"].includes(n.localName)&&n.namespaceURI===i_&&(n.localName!=="r"||[...n.children].every(r=>["rPr","t","tab","br"].includes(r.localName))));if(a.length!==b.length)throw Error("Änderungsexport unterstützt derzeit Textänderungen in bestehenden Absätzen, keine hinzugefügten oder entfernten Absätze. Nutze sonst den Fassungsvergleich.");let id=1,date=new Date().toISOString(),author=String(data.alpProperties?.author||"AlpineWriter"),changed=0;const revision=(kind,runs)=>{const node=xml.createElementNS(i_,"w:"+kind);node.setAttributeNS(i_,"w:id",String(id++));node.setAttributeNS(i_,"w:author",author);node.setAttributeNS(i_,"w:date",date);for(const original of runs){const clone=xml.importNode(original,true);if(kind==="del")for(const t of l_(clone,"t")){const del=xml.createElementNS(i_,"w:delText");for(const attr of [...t.attributes])del.setAttributeNS(attr.namespaceURI,attr.name,attr.value);del.textContent=t.textContent;t.replaceWith(del)}node.append(clone)}return node};for(let k=0;k<a.length;k++){if(plain(a[k])===plain(b[k]))continue;if(!simple(a[k])||!simple(b[k]))throw Error("Ein geänderter Absatz enthält komplexe Objekte. Änderungsexport für diesen Absatz noch nicht unterstützt.");const previous=[...a[k].children].filter(n=>n.localName==="r"),current=[...b[k].children].filter(n=>n.localName==="r");for(const run of current)run.remove();if(previous.length)b[k].append(revision("del",previous));if(current.length)b[k].append(revision("ins",current));changed++}if(!changed)throw Error("Keine Textänderungen gefunden; reine Formatänderungen werden nicht als Revision exportiert.");zip.file("word/document.xml",new XMLSerializer().serializeToString(xml));return zip.generateAsync({type:"blob",mimeType:"application/vnd.openxmlformats-officedocument.wordprocessingml.document",compression:"DEFLATE"})}
function C_(e,t){return S_([{data:e,html:t}])}''')
dr('alpTemplate as exportDotx};','alpTemplate as exportDotx,alpRevisionDocx as exportRevisionDocx};')
# Expose the explicit revision export in Word review ribbon; no change to default DOCX behavior.
rep('alpButton("Änderungen markieren","±",alpChangeMarks)),','alpButton("Änderungen markieren","±",alpChangeMarks),alpButton("Word mit Änderungen speichern","W",alpExportRevision)),')
rep('function alpChangeMarks(){','''async function alpExportRevision(){try{const {exportRevisionDocx}=await import("./'''+docx.name+'''");n(r.name+"-Änderungen.docx",await exportRevisionDocx(M,G(i.innerHTML)),"application/vnd.openxmlformats-officedocument.wordprocessingml.document");r.notice("Word-Datei mit sichtbaren Änderungsmarkierungen gespeichert.")}catch(error){r.notice(error.message)}}
function alpChangeMarks(){''')
s=s.replace('`0.1.45`','`0.1.46`').replace('"Version 0.1.45"','"Version 0.1.46"');js.write_text(s);docx.write_text(d)
renames={p.name:p.name.replace('-0145.','-0146.') for p in (js,css,docx)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,docx):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0146-"+hashlib.sha256((s+d).encode()).hexdigest()[:10]+m[2],sw.read_text()))
