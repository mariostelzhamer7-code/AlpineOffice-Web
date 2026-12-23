import sys,re,hashlib,shutil,json
from pathlib import Path
root,src=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0208.js'));css=next(assets.glob('index-*-0208.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.2.8`')==1
s=s.replace('yn=`0.2.8`','yn=`0.2.9`').replace('./alpinepdf-0208.js','./alpinepdf-0209.js')
notes=['Gemeinsame Auswahl nativer PDF-Texte, Bilder und Vektorgrafiken','Objekte gruppieren, ausrichten, verschieben und mit Hilfslinien einrasten','Zeichenreihenfolge und Vektorgrafiken direkt bearbeiten','PDF-Objekte zwischen Seiten desselben Dokuments kopieren']
old=['Gemischt formatierte PDF-Textobjekte gemeinsam auswählen und bearbeiten','Textblöcke direkt mit der Maus verschieben und proportional skalieren','Bilder direkt drehen, spiegeln, duplizieren und proportional skalieren','Layoutprüfung für mehrseitige Rechnungen und Angebote']
for a,b in zip(old,notes):s=s.replace(a,b)
js.write_text(s)
css.write_text(css.read_text()+'''\n/* Native PDF objects */ .alp-pdf-object-panel{display:grid;gap:8px;min-width:0}.alp-pdf-object-controls{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:5px}.alp-pdf-object-controls button{white-space:normal;overflow-wrap:anywhere;min-width:0;padding:7px 4px;font-size:12px}.alp-pdf-object-choices{max-height:160px;overflow:auto;display:grid;gap:3px}.alp-pdf-object-choices button{text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}.alp-pdf-object-choices button[aria-pressed=true]{background:#1967a2;color:white}.alp-pdf-object-target{position:absolute!important;box-sizing:border-box!important;pointer-events:auto!important;border:1px dashed #1967a299!important;padding:0!important;min-width:0!important;min-height:0!important;background:transparent!important;cursor:pointer!important}.alp-pdf-object-target[aria-pressed=true]{background:#1967a222!important;border:2px solid #1967a2!important}.alp-pdf-object-frame{position:absolute;box-sizing:border-box;pointer-events:none;border:1px solid #1967a2;z-index:600}.alp-pdf-object-move{position:absolute!important;left:0;top:-23px;pointer-events:auto!important;cursor:move;touch-action:none;width:26px!important;height:24px!important;min-height:0!important;padding:0!important;color:#fff!important;background:#1967a2!important;border:1px solid white!important}.alp-pdf-snap-guide{position:absolute;pointer-events:none;background:#d82385;z-index:700}.alp-pdf-snap-guide.x{top:0;bottom:0;width:1px}.alp-pdf-snap-guide.y{left:0;right:0;height:1px}\n''')
names=['alpinepdf-0209.js','pdf-edit-0209.js']
for n in names:shutil.copyfile(src/n,assets/n)
extra=['assets/'+n for n in names]
renames={p.name:p.name.replace('-0208.','-0209.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
(root/'version.json').write_text(json.dumps({'version':'0.2.9','date':'2026-12-23','notes':notes},ensure_ascii=False))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pages-0209-"+hashlib.sha256((''.join((src/n).read_text() for n in names)).encode()).hexdigest()[:10]+m[2],v)
m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files=sorted(set(files+extra));v=v[:m.start(1)]+json.dumps(files)+v[m.end(1):];sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.2.9: native PDF object editing')
