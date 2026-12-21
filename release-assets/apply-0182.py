import sys,re,hashlib
from pathlib import Path
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0181.js'));css=next(assets.glob('index-*-0181.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
# Image-border helper must be available to the global imported HTML sanitizer as well as the Writer UI.
m=re.search(r'function alpSetImageBorder\(image,color,width\)\{[^{}]+\}',s);assert m
helper=m.group();assert s.count(helper)==1
s=s.replace(helper,'',1);anchor='function G(e){';assert s.count(anchor)==1
s=s.replace(anchor,helper+'\n'+anchor,1)
s=s.replace('`0.1.81`','`0.1.82`').replace('"Version 0.1.81"','"Version 0.1.82"')
js.write_text(s)
renames={js.name:js.name.replace('-0181.','-0182.'),css.name:css.name.replace('-0181.','-0182.')}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-import-0182-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
