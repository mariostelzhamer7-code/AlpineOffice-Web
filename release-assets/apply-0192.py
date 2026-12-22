import sys,re,hashlib,shutil,json
from pathlib import Path
root,source=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0191.js'));css=next(assets.glob('index-*-0191.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.1.91`')==1
s=s.replace('yn=`0.1.91`','yn=`0.1.92`').replace('./alpinepdf-0191.js','./alpinepdf-0192.js')
js.write_text(s)
css.write_text(css.read_text()+'\n'+(source/'writer-ribbon-0192.css').read_text())
names=['alpinepdf-0192.js','pdf-tools-0192.js','pdf-edit-0192.js','pdf-security-0192.js']
for name in names:shutil.copyfile(source/name,assets/name)
extra=['assets/'+n for n in names]
if len(sys.argv)>3:
 dep=Path(sys.argv[3]);dest=assets/'pdf-tools'
 for p in [dep.parent/'pdf-verify-0192-worker.js',*(dep/'@arshad-shah/qpdf-wasm').glob('THIRD_PARTY_LICENSES*')]:
  if p.is_file():shutil.copyfile(p,dest/p.name);extra.append(str((dest/p.name).relative_to(root)))
 assert (dest/'pdf-verify-0192-worker.js').is_file()
renames={p.name:p.name.replace('-0191.','-0192.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
# Preserve prior native editor module for regression tests, as well as password import.
v=sw.read_text();m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files=[f for f in files if f not in ('assets/alpinepdf-0191.js','assets/pdf-tools-0191.js')]+extra
v=v[:m.start(1)]+json.dumps(sorted(set(files)))+v[m.end(1):];v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pdf-ribbon-0192-"+hashlib.sha256((s+css.read_text() if css.exists() else s+''.join((source/n).read_text() for n in names)).encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.1.92 Writer ribbon and PDF improvements')
