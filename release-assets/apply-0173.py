import sys,re,hashlib
from pathlib import Path
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0172.js'));css=next(assets.glob('index-*-0172.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
a='["↓","⇩","✎","▤","W","W","O","T","‹›","▤"][index]'
b='["↓","⇩","✎","🔒","▤","W","W","O","T","‹›","▤"][index]'
assert a in s;s=s.replace(a,b,1)
a='"Dokumenttitel ändern","PDF-Datei direkt speichern (durchsuchbar)"'
b='"Dokumenttitel ändern","Verschlüsselte AlpineOffice-Datei; lokaler Entwurf bleibt unverschlüsselt","PDF-Datei direkt speichern (durchsuchbar)"'
assert a in s;s=s.replace(a,b,1)
s=s.replace('`0.1.72`','`0.1.73`').replace('"Version 0.1.72"','"Version 0.1.73"');js.write_text(s)
renames={p.name:p.name.replace('-0172.','-0173.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-stability-0173-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
