import sys,re,hashlib,shutil,json
from pathlib import Path
root,src=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0197.js'));css=next(assets.glob('index-*-0197.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.1.97`')==1
s=s.replace('yn=`0.1.97`','yn=`0.1.98`').replace('./alpinepdf-0197.js','./alpinepdf-0198.js')
notes=['Automatische PDF-Formularberechnungen mit verketteten Feldregeln','Zahlen-, Betrags-, Datums- und E-Mail-Validierung sowie bedingte Pflichtfelder','Lokaler JSON-Import und JSON-/CSV-Export von Formulardaten','Formularregeln bleiben in der PDF-Datei gespeichert; keine eingebetteten Skripte']
old=['Mehrere RSA-Signaturen in unterstützten PDF-Dateien ohne Änderung der vorhandenen Revisionen','Lokale Zertifikatsprüfung mit optionalen PEM-Vertrauensankern','Signierte Revisionen getrennt von der aktuellen PDF-Datei prüfen','Neue gemeinsame Fußzeile: Developed in Austria mit runder Österreich-Flagge']
for a,b in zip(old,notes):s=s.replace(a,b)
js.write_text(s)
names=['alpinepdf-0198.js','pdf-forms-0198.js']
for n in names:shutil.copyfile(src/n,assets/n)
renames={p.name:p.name.replace('-0197.','-0198.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
(root/'version.json').write_text(json.dumps({'version':'0.1.98','date':'2026-12-22','notes':notes},ensure_ascii=False))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pdf-forms-0198-"+hashlib.sha256(''.join((src/n).read_text() for n in names).encode()).hexdigest()[:10]+m[2],v)
m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files=sorted(set(files+['assets/'+n for n in names]));v=v[:m.start(1)]+json.dumps(files)+v[m.end(1):];sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.1.98: persistent local PDF form rules, validation and data exchange')
