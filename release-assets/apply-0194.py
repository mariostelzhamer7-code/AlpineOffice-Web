import sys,re,hashlib,json,shutil
from pathlib import Path
root=Path(sys.argv[1]);src=Path(sys.argv[2]);assets=root/'assets'
js=next(assets.glob('index-*-0193.js'));css=next(assets.glob('index-*-0193.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text()
def replace(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
replace('yn=`0.1.93`','yn=`0.1.94`')
replace('./alpinepdf-0192.js','./alpinepdf-0194.js')
replace('[`⚙`,`Einstellungen`],[`?`,`Hilfe`]','[`⚙`,`Einstellungen`],[`↻`,`Updates`],[`?`,`Hilfe`]')
replace('An===`Einstellungen`?mr():An===`Hilfe`?hr():pr()','An===`Einstellungen`?mr():An===`Updates`?alpUpdatesPage():An===`Hilfe`?hr():pr()')
replace('function hr(){',(src/'update-page-0194.js').read_text()+'\nfunction hr(){')
replace('if(t.size>26214400)throw Error(h(`Diese Vorabversion importiert Einzeldateien bis 25 MB.`));','if(t.size>(/\\.pdf$/i.test(t.name)?60*1024*1024:26214400))throw Error(/\\.pdf$/i.test(t.name)?"PDF überschreitet 60 MiB.":h(`Diese Vorabversion importiert Einzeldateien bis 25 MB.`));')
replace('>25*1024*1024)throw Error("PDF überschreitet 25 MB.")','>60*1024*1024)throw Error("PDF überschreitet 60 MiB.")')
replace('function alpQueueRecovery(doc){if(doc.kind!=="writer"||typeof doc.data?.html!=="string")return;const now=Date.now();if(now-(alpRecoveryClock.get(doc.id)||0)<60000)return;let snapshot;try{snapshot=structuredClone(doc);if(JSON.stringify(snapshot).length>4000000)return}catch{return}', 'function alpQueueRecovery(doc,force=false){const isPdf=doc.kind==="pdf"&&typeof doc.data?.pdf==="string"&&doc.data.pdf.length>0;if(!isPdf&&(doc.kind!=="writer"||typeof doc.data?.html!=="string"))return;const now=Date.now();if(!force&&now-(alpRecoveryClock.get(doc.id)||0)<60000)return;let snapshot;try{snapshot=structuredClone(doc);if(isPdf?snapshot.data.pdf.length>84*1024*1024:JSON.stringify(snapshot).length>4000000)return}catch{return}')
replace('if(old[0]?.doc?.updated===snapshot.updated)return;const versions=[{saved:now,doc:snapshot},...old].slice(0,3);while(versions.length>1&&JSON.stringify(versions).length>8000000)versions.pop();store.put({key,versions},key)','if(!force&&old[0]?.doc?.updated===snapshot.updated)return;const versions=[{saved:now,doc:snapshot},...old].slice(0,isPdf?2:3);while(versions.length>1&&(isPdf?versions.reduce((n,v)=>n+(v.doc.data.pdf?.length||0),0)>100*1024*1024:JSON.stringify(versions).length>8000000))versions.pop();store.put({key,versions},key)')
replace('Bis zu drei Wiederherstellungspunkte pro Writer-Dokument, im Abstand von mindestens einer Minute (je Fassung maximal 4 MB).','Bis zu drei Writer-Sicherungen (je 4 MB) oder zwei PDF-Sicherungen (abhängig von Dateigröße und Speicherplatz), mindestens eine Minute zwischen automatischen Sicherungen.')
replace('await Un(i),q.set(i.id,i),Gn(i.id)}function $','await Un(i),q.set(i.id,i),e==="pdf"&&alpQueueRecovery(i),Gn(i.id)}function $')
if 'importPdf:async(bytes,title)=>' in s:
 replace('importPdf:async(bytes,title)=>','snapshot:()=>{alpQueueRecovery(n,true);Z("Sicherungsstand angefordert. Öffne Wiederherstellung zur Kontrolle.")},recover:()=>alpRecoveryDialog(),importPdf:async(bytes,title)=>')
else:
 replace('importPdf:alpOpenPdfBytes','snapshot:()=>{alpQueueRecovery(n,true);Z("Sicherungsstand angefordert. Öffne Wiederherstellung zur Kontrolle.")},recover:()=>alpRecoveryDialog(),importPdf:alpOpenPdfBytes')
# Avoid expensive regular expression checking very large imported recovery snapshots; bound data length.
replace('typeof e.pdf==="string"&&/^(?:[\\w+/]{4})*(?:[\\w+/]{2}==|[\\w+/]{3}=)?$/.test(e.pdf)','typeof e.pdf==="string"&&e.pdf.length<=84*1024*1024&&e.pdf.length%4===0&&/^[A-Za-z0-9+/]*={0,2}$/.test(e.pdf)')
# Preserve approximate source font size on single-line reconstructed Word paragraphs.
pdf_tools=assets/'pdf-tools-0192.js';pt=pdf_tools.read_text()
a="const para=t=>'<w:p><w:r><w:t xml:space=\"preserve\">'+esc(t)+'</w:t></w:r></w:p>';"
b="const para=(t,size,bold)=>'<w:p><w:r>'+(size?'<w:rPr><w:sz w:val=\"'+Math.max(12,Math.min(144,Math.round(size*2)))+'\"/>'+(bold?'<w:b/>':'')+'</w:rPr>':'')+'<w:t xml:space=\"preserve\">'+esc(t)+'</w:t></w:r></w:p>';"
assert a in pt;pt=pt.replace(a,b)
a="for(const r of all[i-1]){if(r.filter(Boolean).length>=2){pending.push(r)}else{flush();body.push(para(r.filter(Boolean).join(' ')))}}flush();"
b="const textItems=(await(await pdf.getPage(i)).getTextContent()).items;for(const r of all[i-1]){if(r.filter(Boolean).length>=2){pending.push(r)}else{flush();const t=r.filter(Boolean).join(' '),m=textItems.find(x=>x.str?.trim()===t.trim());body.push(para(t,m?Math.hypot(m.transform[2],m.transform[3]):null,false))}}flush();"
assert a in pt;pt=pt.replace(a,b);pdf_tools.write_text(pt)
js.write_text(s)
css.write_text(css.read_text()+'\n.alp-update-actions{display:flex;flex-wrap:wrap;gap:12px;margin:12px 0}.alpine-updates .panel{margin-bottom:20px}.alpine-updates li{margin:8px 0}.alp-update-status{min-height:1.5em}\n')
for name in ['alpinepdf-0194.js','pdf-extra-0194.js']:shutil.copyfile(src/name,assets/name)
renames={p.name:p.name.replace('-0193.','-0194.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
release={'version':'0.1.94','date':'2026-12-22','notes':['Updates mit manueller Versionsprüfung','PDF-Lesezeichen, visueller Vergleich und Stapelverarbeitung','Erweiterte PDF-Formularfelder und numerischer Excel-Export','PDF-Dateien bis 60 MiB und zusätzliche lokale Wiederherstellungspunkte']}
(root/'version.json').write_text(json.dumps(release,ensure_ascii=False))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"updates-0194-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],v)
m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files.extend(['assets/alpinepdf-0194.js','assets/pdf-extra-0194.js','version.json']);files=sorted(set(files));v=v[:m.start(1)]+json.dumps(files)+v[m.end(1):];sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.1.94 update center and PDF tools')
