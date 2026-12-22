import sys,re,hashlib,shutil,json
from pathlib import Path
root,src=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0200.js'));css=next(assets.glob('index-*-0200.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.2.0`')==1
s=s.replace('yn=`0.2.0`','yn=`0.2.1`').replace('./alpinepdf-0200.js','./alpinepdf-0201.js')
notes=['PDF/A-2b-Archivkopie mit durchsuchbarer Unicode-Textebene','Originales Seitenbild bleibt erhalten; reine Bildkopie weiterhin auswählbar','Update installieren erscheint nur bei einer tatsächlich neueren Version','Unabhängige PDF/A-Prüfung mit veraPDF und Textvergleich im Browser']
old=['Lokale OCR in Deutsch, Englisch, Rumänisch, Polnisch und Ukrainisch','Automatische mehrsprachige OCR und Anzeige der Erkennungskonfidenz','Durchsuchbare Scan-PDFs mit eingebetteter Unicode-Schrift','Erkennung regelmäßig ausgerichteter Tabellen und XLSX-Export']
for a,b in zip(old,notes):s=s.replace(a,b)
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
replace('const install=t("Update installieren",()=>{}, {class:"primary",disabled:true});','const install=t("Update installieren",()=>{}, {class:"primary",disabled:true});install.disabled=true;')
replace('check.disabled=true;install.disabled=true;status.textContent="Suche nach Updates …"','check.disabled=true;install.disabled=true;install.remove();status.textContent="Suche nach Updates …"')
replace('install.disabled=!newer;','install.disabled=!newer;if(newer)check.parentElement?.append(install);')
replace('class:"alp-update-actions"},check,install)','class:"alp-update-actions"},check)')
replace('install.addEventListener("click",$(async()=>{if(Tn.length','install.addEventListener("click",$(async()=>{if(install.disabled||!install.isConnected)return;if(Tn.length')
js.write_text(s)
names=['alpinepdf-0201.js','pdfa-0201.js']
for n in names:shutil.copyfile(src/n,assets/n)
extra=['assets/'+n for n in names]
renames={p.name:p.name.replace('-0200.','-0201.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
(root/'version.json').write_text(json.dumps({'version':'0.2.1','date':'2026-12-22','notes':notes},ensure_ascii=False))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pdfa-0201-"+hashlib.sha256(''.join((src/n).read_text() for n in names).encode()).hexdigest()[:10]+m[2],v)
m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files=sorted(set(files+extra));v=v[:m.start(1)]+json.dumps(files)+v[m.end(1):];sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.2.1: searchable PDF/A export and conditional update button')
