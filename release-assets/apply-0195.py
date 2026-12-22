import sys,re,hashlib,shutil,json
from pathlib import Path
root,src=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0194.js'));css=next(assets.glob('index-*-0194.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.1.94`')==1
s=s.replace('yn=`0.1.94`','yn=`0.1.95`').replace('./alpinepdf-0194.js','./alpinepdf-0195.js')
s=s.replace('Neuer Menüpunkt Updates mit manueller Versionsprüfung.','Originalschriften bleiben bei unterstützten PDF-Textänderungen erhalten.').replace('AlpinePDF: Lesezeichen, visueller Vergleich und Stapelverarbeitung.','Absatzumbruch auch mit unterstützten eingebetteten Schriften.').replace('Erweiterte PDF-Formularfelder und numerischer Excel-Export.','Nicht verfügbare Zeichen werden gemeldet statt unbemerkt ersetzt.').replace('PDF-Dateien bis 60 MiB und zusätzliche lokale Wiederherstellungspunkte.','Direkte Textbearbeitung mit Zeilenumbruch und Begrenzung auf erkannte freie Textbereiche.')
js.write_text(s)
names=['alpinepdf-0195.js','pdf-edit-0195.js','pdf-extra-0195.js']
for name in names:shutil.copyfile(src/name,assets/name)
renames={p.name:p.name.replace('-0194.','-0195.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
release={'version':'0.1.95','date':'2026-12-22','notes':['Originalschriften bei unterstützten eingebetteten Schriftzeichen erhalten','Automatischer Umbruch und Absatzbearbeitung in der Originalschrift','Bewusste Auswahl einer Ersatzschrift für fehlende Zeichen','Direkte Textbearbeitung mit mehrzeiligem Editor']}
(root/'version.json').write_text(json.dumps(release,ensure_ascii=False))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pdf-originalfonts-0195-"+hashlib.sha256(''.join((src/n).read_text() for n in names).encode()).hexdigest()[:10]+m[2],v)
m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files.extend('assets/'+n for n in names);files=sorted(set(files));v=v[:m.start(1)]+json.dumps(files)+v[m.end(1):];sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.1.95: original-font text reflow')
