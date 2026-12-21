import sys,re,hashlib
from pathlib import Path
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0173.js'));css=next(assets.glob('index-*-0173.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
# Mobile dashboards scroll normally; the suite footer must never float over content.
# Include iPads in landscape even when a trackpad is attached.
css.write_text(css.read_text()+'''
@media screen and (max-width:820px), screen and (max-width:1366px) and (any-pointer:coarse) {
 .suite>main>footer {
   position:static;
   inset:auto;
   z-index:auto;
   flex-shrink:0;
 }
}
''')
s=s.replace('`0.1.73`','`0.1.74`').replace('"Version 0.1.73"','"Version 0.1.74"');js.write_text(s)
renames={p.name:p.name.replace('-0173.','-0174.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"mobile-footer-0174-"+hashlib.sha256((s+next(assets.glob('index-*-0174.css')).read_text()).encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
