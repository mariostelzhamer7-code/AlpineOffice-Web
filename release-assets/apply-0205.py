import sys,re,hashlib,shutil,json
from pathlib import Path
root,src=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0204.js'));css=next(assets.glob('index-*-0204.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.2.4`')==1
s=s.replace('yn=`0.2.4`','yn=`0.2.5`').replace('./alpinepdf-0204.js','./alpinepdf-0205.js')
notes=['PDF-Seiten extrahieren, teilen und zusammenführen mit nativen Ebenen','Ebenensichtbarkeit, Sperren, Gruppen und alternative Konfigurationen erhalten','Mehrere Seiten drehen und gesamte Seitenreihenfolge ändern','Schutz vor versehentlich gekoppelten Seiten- und Formularstrukturen']
old=['PDF-Formularfelder direkt auf der Seite ausfüllen und live berechnen','Native PDF-Feldeigenschaften: Pflichtfeld, Schreibschutz, Tooltip und Zeichenbegrenzung','XFDF-Import und -Export zusätzlich zu JSON und CSV','Verbesserte Auswahlfelder und Unicode-Erscheinungsbilder']
for a,b in zip(old,notes):s=s.replace(a,b)
js.write_text(s)
names=['alpinepdf-0205.js','pdf-pages-0205.js']
for n in names:shutil.copyfile(src/n,assets/n)
extra=['assets/'+n for n in names]
renames={p.name:p.name.replace('-0204.','-0205.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
(root/'version.json').write_text(json.dumps({'version':'0.2.5','date':'2026-12-23','notes':notes},ensure_ascii=False))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pages-0205-"+hashlib.sha256((''.join((src/n).read_text() for n in names)).encode()).hexdigest()[:10]+m[2],v)
m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files=sorted(set(files+extra));v=v[:m.start(1)]+json.dumps(files)+v[m.end(1):];sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.2.5: layer-aware PDF page organization')
