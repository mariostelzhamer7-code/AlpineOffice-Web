import sys,re,hashlib,shutil,json
from pathlib import Path
root,src=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0207.js'));css=next(assets.glob('index-*-0207.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.2.7`')==1
s=s.replace('yn=`0.2.7`','yn=`0.2.8`').replace('./alpinepdf-0207.js','./alpinepdf-0208.js')
notes=['Gemischt formatierte PDF-Textobjekte gemeinsam auswählen und bearbeiten','Textblöcke direkt mit der Maus verschieben und proportional skalieren','Bilder direkt drehen, spiegeln, duplizieren und proportional skalieren','Layoutprüfung für mehrseitige Rechnungen und Angebote']
old=['Direkter PDF-Editor mit korrekter effektiver Schriftgröße auch bei skalierten Textmatrizen','Schriftart, Größe, Farbe, Fett und Kursiv direkt beim Bearbeiten','Benachbarte gleich formatierte Zeilen gemeinsam bearbeiten und umbrechen','Textposition und Umbruchbreite direkt einstellen']
for a,b in zip(old,notes):s=s.replace(a,b)
js.write_text(s)
css.write_text(css.read_text()+'''\n/* PDF inline text takes its visual metrics from PDF.js, not nominal Tf. */\n.alp-pdf-inline-editor{overflow:hidden!important;white-space:pre-wrap!important;scrollbar-width:none!important;text-size-adjust:none!important;-webkit-text-size-adjust:none!important;}\n.alp-pdf-inline-actions{display:grid;gap:8px;min-width:0;padding-top:8px;border-top:1px solid var(--line);}.alp-pdf-inline-actions label{min-width:0;display:grid;gap:3px;}.alp-pdf-inline-actions :is(select,input){width:100%;min-width:0;box-sizing:border-box;}.alp-pdf-inline-actions .alp-pdf-fieldgrid{grid-template-columns:repeat(2,minmax(0,1fr));}\n.alp-pdf-edit-target[aria-pressed=true]{background:#1967a222!important;border:2px solid #1967a2!important;}\n.alp-pdf-block-frame{position:absolute;box-sizing:border-box;pointer-events:none;border:1px dashed #1967a2;z-index:6;overflow:visible;}\n.alp-pdf-block-frame .alp-pdf-block-text{border:1px solid #1967a255!important;outline:none!important;white-space:pre!important;}\n.alp-pdf-block-move,.alp-pdf-block-resize{position:absolute!important;pointer-events:auto!important;z-index:8;min-width:0!important;min-height:0!important;height:24px!important;width:26px!important;padding:0!important;border:1px solid white!important;background:#1967a2!important;color:white!important;touch-action:none!important;}\n.alp-pdf-block-move{top:-25px;left:0;cursor:move}.alp-pdf-block-resize{bottom:-13px;right:-13px;cursor:nwse-resize}.alp-pdf-image-target.selected{border-color:#1967a2!important}.alp-pdf-image-actions{display:grid;gap:8px;min-width:0}.alp-pdf-mixed-panel{display:grid;gap:8px;min-width:0;margin-top:8px;}\n''')
names=['alpinepdf-0208.js','pdf-edit-0208.js']
for n in names:shutil.copyfile(src/n,assets/n)
extra=['assets/'+n for n in names]
renames={p.name:p.name.replace('-0207.','-0208.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
(root/'version.json').write_text(json.dumps({'version':'0.2.8','date':'2026-12-23','notes':notes},ensure_ascii=False))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pages-0208-"+hashlib.sha256((''.join((src/n).read_text() for n in names)).encode()).hexdigest()[:10]+m[2],v)
m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files=sorted(set(files+extra));v=v[:m.start(1)]+json.dumps(files)+v[m.end(1):];sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.2.8: native PDF text and navigation')
