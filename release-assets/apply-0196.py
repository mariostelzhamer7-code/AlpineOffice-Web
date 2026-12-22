import sys,re,hashlib,shutil,json
from pathlib import Path
root,src=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0195.js'));css=next(assets.glob('index-*-0195.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.1.95`')==1
s=s.replace('yn=`0.1.95`','yn=`0.1.96`').replace('./alpinepdf-0195.js','./alpinepdf-0196.js')
notes=['Native Vektorgrafiken verschieben, skalieren, drehen und einfärben','Bildersatz proportional einpassen und Bilder spiegeln','Grafiken duplizieren, löschen und benachbarte Objekte umsortieren','Proportionale Bildskalierung und Zuschnitt zurücksetzen']
old=['Originalschriften bleiben bei unterstützten PDF-Textänderungen erhalten.','Absatzumbruch auch mit unterstützten eingebetteten Schriften.','Nicht verfügbare Zeichen werden gemeldet statt unbemerkt ersetzt.','Direkte Textbearbeitung mit Zeilenumbruch und Begrenzung auf erkannte freie Textbereiche.']
for a,b in zip(old,notes):s=s.replace(a,b+'.')
js.write_text(s)
names=['alpinepdf-0196.js','pdf-edit-0196.js','pdf-extra-0196.js','pdf-graphics-0196.js']
for name in names:shutil.copyfile(src/name,assets/name)
renames={p.name:p.name.replace('-0195.','-0196.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
release={'version':'0.1.96','date':'2026-12-22','notes':notes}
(root/'version.json').write_text(json.dumps(release,ensure_ascii=False))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pdf-graphics-0196-"+hashlib.sha256(''.join((src/n).read_text() for n in names).encode()).hexdigest()[:10]+m[2],v)
m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files.extend('assets/'+n for n in names);files=sorted(set(files));v=v[:m.start(1)]+json.dumps(files)+v[m.end(1):];sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.1.96: native vector and image tools')
