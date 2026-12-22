import sys,re,hashlib,shutil,json
from pathlib import Path
root,source=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0187.js'));css=next(assets.glob('index-*-0187.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.1.87`')==1
s=s.replace('yn=`0.1.87`','yn=`0.1.88`').replace('./alpinepdf-0187.js','./alpinepdf-0188.js');js.write_text(s)
for name in ['alpinepdf-0188.js','pdf-edit-0188.js']:shutil.copyfile(source/name,assets/name)
rules='''
.alp-pdf-fieldgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.alp-pdf-form textarea{width:100%;min-width:0;box-sizing:border-box}
.alp-pdf-form .alp-pdf-form{max-height:none;overflow:visible;padding:0;gap:8px}
.alp-pdf-workspace .alp-pdf-tool{min-width:56px;padding-inline:.25rem!important}
.alp-pdf-object-list{display:grid;gap:4px;max-height:140px;overflow:auto;padding:2px}
.alp-pdf-object-choice{text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0;padding:6px 8px}
.alp-pdf-object-choice[aria-pressed=true]{border-color:#b72c42;background:#fbe9ed;color:#8f2336}
'''
css.write_text(css.read_text()+'\n'+rules)
renames={p.name:p.name.replace('-0187.','-0188.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files=[f for f in files if f not in ('assets/alpinepdf-0187.js','assets/pdf-edit-0187.js')]+['assets/alpinepdf-0188.js','assets/pdf-edit-0188.js'];v=v[:m.start(1)]+json.dumps(sorted(set(files)))+v[m.end(1):];v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pdf-edit-0188-"+hashlib.sha256((s+(source/'alpinepdf-0188.js').read_text()+(source/'pdf-edit-0188.js').read_text()).encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.1.88 AlpinePDF native object editing and insert tools')
