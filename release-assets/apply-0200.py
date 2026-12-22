import sys,re,hashlib,shutil,json
from pathlib import Path
root,src=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0199.js'));css=next(assets.glob('index-*-0199.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.1.99`')==1
s=s.replace('yn=`0.1.99`','yn=`0.2.0`').replace('./alpinepdf-0199.js','./alpinepdf-0200.js')
notes=['Lokale OCR in Deutsch, Englisch, Rumänisch, Polnisch und Ukrainisch','Automatische mehrsprachige OCR und Anzeige der Erkennungskonfidenz','Durchsuchbare Scan-PDFs mit eingebetteter Unicode-Schrift','Erkennung regelmäßig ausgerichteter Tabellen und XLSX-Export']
for a,b in zip(['Bearbeitbare Word-Rekonstruktion mit Schriftformaten, Tabellenbreiten und Seitenformaten','Excel-Export mit Zahlen, Beträgen, Datums- und Prozentformaten','PowerPoint-Rekonstruktion mit getrennten Text-, Bild- und Rechteckobjekten','Überarbeitete rumänische Oberfläche, Ukrainisch und runde Originalflaggen in der Sprachauswahl'],notes):s=s.replace(a,b)
js.write_text(s)
names=['alpinepdf-0200.js','pdf-ocr-0200.js']
for n in names:shutil.copyfile(src/n,assets/n)
extra=['assets/'+n for n in names]
if len(sys.argv)>3:
 dep=Path(sys.argv[3]);dest=assets/'pdf-tools';(dest/'lang').mkdir(exist_ok=True,parents=True)
 def copy(a,b):
  shutil.copyfile(a,b);extra.append(b.relative_to(root).as_posix())
 for lang in ['ron','pol','ukr']:
  pkg=dep/'@tesseract.js-data'/lang
  copy(pkg/'4.0.0_best_int'/f'{lang}.traineddata.gz',dest/'lang'/f'{lang}.traineddata.gz')
  for p in pkg.glob('LICENSE*'):
   if p.is_file():copy(p,dest/f'LICENSE-ocr-{lang}.txt');break
 copy(dep.parent/'fontkit-0200.js',dest/'fontkit-0200.js')
 copy(Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),dest/'DejaVuSans.ttf')
 copy(Path('/usr/share/doc/fonts-dejavu-core/copyright'),dest/'LICENSE-DejaVu.txt')
 for p in (dep/'@pdf-lib/fontkit').glob('LICENSE*'):
  if p.is_file():copy(p,dest/'LICENSE-fontkit.txt');break
renames={p.name:p.name.replace('-0199.','-0200.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
(root/'version.json').write_text(json.dumps({'version':'0.2.0','date':'2026-12-22','notes':notes},ensure_ascii=False))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"ocr-0200-"+hashlib.sha256(''.join((src/n).read_text() for n in names).encode()).hexdigest()[:10]+m[2],v)
m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files=sorted(set(files+extra));v=v[:m.start(1)]+json.dumps(files)+v[m.end(1):];sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.2.0: multilingual local OCR and Unicode searchable PDFs')
