import sys,re,hashlib,shutil,json
from pathlib import Path
root,src=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0206.js'));css=next(assets.glob('index-*-0206.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.2.6`')==1
s=s.replace('yn=`0.2.6`','yn=`0.2.7`').replace('./alpinepdf-0206.js','./alpinepdf-0207.js')
notes=['Direkter PDF-Editor mit korrekter effektiver Schriftgröße auch bei skalierten Textmatrizen','Schriftart, Größe, Farbe, Fett und Kursiv direkt beim Bearbeiten','Benachbarte gleich formatierte Zeilen gemeinsam bearbeiten und umbrechen','Textposition und Umbruchbreite direkt einstellen']
old=['Direkte PDF-Textbearbeitung gemischt formatierter Textzeilen und weiterer Originalschriften','Verschachtelte Lesezeichen erstellen, umbenennen und entfernen','Verlinktes Inhaltsverzeichnis, interne Links und Anhangverwaltung','Erweiterte Textsuche mit Trefferanzahl und Kontext']
for a,b in zip(old,notes):s=s.replace(a,b)
js.write_text(s)
css.write_text(css.read_text()+'''\n/* PDF inline text takes its visual metrics from PDF.js, not nominal Tf. */\n.alp-pdf-inline-editor{overflow:hidden!important;white-space:pre-wrap!important;scrollbar-width:none!important;text-size-adjust:none!important;-webkit-text-size-adjust:none!important;}\n.alp-pdf-inline-actions{display:grid;gap:8px;min-width:0;padding-top:8px;border-top:1px solid var(--line);}.alp-pdf-inline-actions label{min-width:0;display:grid;gap:3px;}.alp-pdf-inline-actions :is(select,input){width:100%;min-width:0;box-sizing:border-box;}.alp-pdf-inline-actions .alp-pdf-fieldgrid{grid-template-columns:repeat(2,minmax(0,1fr));}\n''')
names=['alpinepdf-0207.js','pdf-edit-0207.js']
for n in names:shutil.copyfile(src/n,assets/n)
extra=['assets/'+n for n in names]
renames={p.name:p.name.replace('-0206.','-0207.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
(root/'version.json').write_text(json.dumps({'version':'0.2.7','date':'2026-12-23','notes':notes},ensure_ascii=False))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pages-0207-"+hashlib.sha256((''.join((src/n).read_text() for n in names)).encode()).hexdigest()[:10]+m[2],v)
m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files=sorted(set(files+extra));v=v[:m.start(1)]+json.dumps(files)+v[m.end(1):];sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.2.7: native PDF text and navigation')
