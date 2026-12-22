import sys,re,hashlib,shutil,json
from pathlib import Path
root,src=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0201.js'));css=next(assets.glob('index-*-0201.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.2.1`')==1
s=s.replace('yn=`0.2.1`','yn=`0.2.2`').replace('./alpinepdf-0201.js','./alpinepdf-0202.js')
notes=['Endgültige PDF-Schwärzung mit neu aufgebauten Seiten und optionaler OCR-Textebene','Originale PDF-Objekte, Anhänge, Formulare und Metadaten werden nicht übernommen','Dunkelmodus: bessere Kontraste in Menüs, Dialogen, Writer, Calc und PDF','Dokumentfarben und Druckansicht bleiben unverändert']
old=['PDF/A-2b-Archivkopie mit durchsuchbarer Unicode-Textebene','Originales Seitenbild bleibt erhalten; reine Bildkopie weiterhin auswählbar','Update installieren erscheint nur bei einer tatsächlich neueren Version','Unabhängige PDF/A-Prüfung mit veraPDF und Textvergleich im Browser']
for a,b in zip(old,notes):s=s.replace(a,b)
dark=(src/'dark-0202.css').read_text()
css.write_text(css.read_text()+'\n@media (prefers-color-scheme:dark){\n'+dark.replace('@DARK@',':root:not([data-theme=light])')+'\n}\n'+dark.replace('@DARK@',':root[data-theme=dark]')+'\n')
js.write_text(s)
names=['alpinepdf-0202.js','pdf-redact-0202.js']
for n in names:shutil.copyfile(src/n,assets/n)
extra=['assets/'+n for n in names]
renames={p.name:p.name.replace('-0201.','-0202.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
(root/'version.json').write_text(json.dumps({'version':'0.2.2','date':'2026-12-22','notes':notes},ensure_ascii=False))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"redact-dark-0202-"+hashlib.sha256((''.join((src/n).read_text() for n in names)+dark).encode()).hexdigest()[:10]+m[2],v)
m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files=sorted(set(files+extra));v=v[:m.start(1)]+json.dumps(files)+v[m.end(1):];sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.2.2: irreversible redaction and dark mode contrast')
