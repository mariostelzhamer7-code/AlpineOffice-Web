import sys,re,hashlib,shutil,json
from pathlib import Path
root,src=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0203.js'));css=next(assets.glob('index-*-0203.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.2.3`')==1
s=s.replace('yn=`0.2.3`','yn=`0.2.4`').replace('./alpinepdf-0203.js','./alpinepdf-0204.js')
notes=['PDF-Formularfelder direkt auf der Seite ausfüllen und live berechnen','Native PDF-Feldeigenschaften: Pflichtfeld, Schreibschutz, Tooltip und Zeichenbegrenzung','XFDF-Import und -Export zusätzlich zu JSON und CSV','Verbesserte Auswahlfelder und Unicode-Erscheinungsbilder']
old=['Native PDF-Ebenen (OCG) ein- und ausblenden, erstellen und umbenennen','Ebenen sperren und entsperren','Isolierte native Text-, Bild- und Vektorobjekte Ebenen zuordnen','Vorhandene Ebenen und Standardkonfiguration erhalten']
for a,b in zip(old,notes):s=s.replace(a,b)
js.write_text(s)
css.write_text(css.read_text()+'\n'+(src/'forms-0204.css').read_text())
names=['alpinepdf-0204.js','pdf-forms-0204.js']
for n in names:shutil.copyfile(src/n,assets/n)
extra=['assets/'+n for n in names]
renames={p.name:p.name.replace('-0203.','-0204.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
(root/'version.json').write_text(json.dumps({'version':'0.2.4','date':'2026-12-22','notes':notes},ensure_ascii=False))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"forms-0204-"+hashlib.sha256((''.join((src/n).read_text() for n in names)).encode()).hexdigest()[:10]+m[2],v)
m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files=sorted(set(files+extra));v=v[:m.start(1)]+json.dumps(files)+v[m.end(1):];sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.2.4: interactive PDF forms')
