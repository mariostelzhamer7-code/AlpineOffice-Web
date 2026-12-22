import sys,re,hashlib,json
from pathlib import Path
root=Path(sys.argv[1]);assets=root/'assets'
js=next(assets.glob('index-*-0192.js'));css=next(assets.glob('index-*-0192.css'));sw=root/'sw.js';html=root/'index.html';pdf=assets/'pdf-tools-0192.js'
s=pdf.read_text();old="out.setTitle(title);out.setCreator('AlpineOffice');out.setProducer('AlpineOffice');out.setCreationDate(now);out.setModificationDate(now);"
assert s.count(old)==1
# New archive copies receive a unique 128-bit identifier, identical for creation and last revision.
s=s.replace(old,old+"\n const id=lib.PDFHexString.of([...crypto.getRandomValues(new Uint8Array(16))].map(x=>x.toString(16).padStart(2,'0')).join(''));out.context.trailerInfo.ID=out.context.obj([id,id]);")
pdf.write_text(s)
j=js.read_text();assert j.count('yn=`0.1.92`')==1;js.write_text(j.replace('yn=`0.1.92`','yn=`0.1.93`'))
renames={p.name:p.name.replace('-0192.','-0193.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pdf-archive-0193-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
m=re.search(r'const files = (\[.*?\]);',v)
for f in json.loads(m[1]):assert (root/f).is_file(),f
print('0.1.93 PDF/A unique file identifiers')
