import sys,re,hashlib
from pathlib import Path
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0180.js'));css=next(assets.glob('index-*-0180.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
def rep(s,a,b):
 assert s.count(a)==1,(a[:120],s.count(a))
 return s.replace(a,b,1)
s=rep(s,'function alpReviewContainer(html){const root=document.createElement("div");root.innerHTML=G(html||"");return root}', 'function alpReviewContainer(html){const root=document.createElement("div");root.innerHTML=G(html||"");for(const node of [...root.childNodes])if(node.nodeType===3){if(!node.textContent.trim()){node.remove();continue}const p=document.createElement("p");node.replaceWith(p);p.append(node)}return root}')
s=rep(s,'live=[...i.children].filter(x=>!x.hasAttribute("data-alp-note-list")),groups=alpDiffBlocks','live=[...i.childNodes].filter(x=>x.nodeType===1&&!x.hasAttribute("data-alp-note-list")||x.nodeType===3&&x.textContent.trim()),groups=alpDiffBlocks')
s=rep(s,'node.scrollIntoView({block:"center"})}\n function draw(){const matches=groups','(node.nodeType===3?node.parentElement:node).scrollIntoView({block:"center"})}\n function draw(){const matches=groups')
s=s.replace('`0.1.80`','`0.1.81`').replace('"Version 0.1.80"','"Version 0.1.81"')
js.write_text(s)
renames={js.name:js.name.replace('-0180.','-0181.'),css.name:css.name.replace('-0180.','-0181.')}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-review-0181-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
