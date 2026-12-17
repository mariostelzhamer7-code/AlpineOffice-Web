from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js,=assets.glob('index-*-0132.js');css,=assets.glob('index-*-0132.css');sw=root/'sw.js';html=root/'index.html'
s=js.read_text()
a='if(i.contains(issue.range.commonAncestorContainer)){p("insertText",issue.replacement,issue.range);show()}'
b='if(i.contains(issue.range.commonAncestorContainer)){const range=issue.range.cloneRange();r.close();p(issue.replacement?"insertText":"delete",issue.replacement||null,range);show()}'
assert s.count(a)==1
s=s.replace(a,b).replace('`0.1.32`','`0.1.33`').replace('"Version 0.1.32"','"Version 0.1.33"')
js.write_text(s)
renames={p.name:p.name.replace('-0132.','-0133.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0133-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],sw.read_text()))
