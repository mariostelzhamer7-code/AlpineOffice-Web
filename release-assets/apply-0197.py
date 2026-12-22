import sys,re,hashlib,shutil,json
from pathlib import Path
root,src=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0196.js'));css=next(assets.glob('index-*-0196.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.1.96`')==1;assert s.count('A product of Austria')==1
s=s.replace('yn=`0.1.96`','yn=`0.1.97`').replace('./alpinepdf-0196.js','./alpinepdf-0197.js').replace('A product of Austria','Developed in Austria')
notes=['Mehrere RSA-Signaturen in unterstützten PDF-Dateien ohne Änderung der vorhandenen Revisionen','Lokale Zertifikatsprüfung mit optionalen PEM-Vertrauensankern','Signierte Revisionen getrennt von der aktuellen PDF-Datei prüfen','Neue gemeinsame Fußzeile: Developed in Austria mit runder Österreich-Flagge']
old=['Native Vektorgrafiken verschieben, skalieren, drehen und einfärben','Bildersatz proportional einpassen und Bilder spiegeln','Grafiken duplizieren, löschen und benachbarte Objekte umsortieren','Proportionale Bildskalierung und Zuschnitt zurücksetzen']
for a,b in zip(old,notes):s=s.replace(a,b)
js.write_text(s)
names=['alpinepdf-0197.js','pdf-security-0197.js']
for n in names:shutil.copyfile(src/n,assets/n)
extra=['assets/'+n for n in names]
if len(sys.argv)>3:
 dep=Path(sys.argv[3]);dest=assets/'pdf-tools';dest.mkdir(exist_ok=True)
 for n in ['pdf-sign-0197-worker.js','pdf-verify-0197-worker.js']:
  shutil.copyfile(dep.parent/n,dest/n);extra.append('assets/pdf-tools/'+n)
renames={p.name:p.name.replace('-0196.','-0197.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
(root/'version.json').write_text(json.dumps({'version':'0.1.97','date':'2026-12-22','notes':notes},ensure_ascii=False))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pdf-signatures-0197-"+hashlib.sha256(''.join((src/n).read_text() for n in names).encode()).hexdigest()[:10]+m[2],v)
m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files=sorted(set(files+extra));v=v[:m.start(1)]+json.dumps(files)+v[m.end(1):];sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.1.97: incremental signatures, local certificate trust and Austrian branding')
