"""Synchronize ruler controls across cached Writer ribbon tabs."""
from pathlib import Path
import hashlib,json,re,sys
root=Path(sys.argv[1]); assets=root/"assets"; js,=assets.glob("index-*-0126.js");css,=assets.glob("index-*-0126.css")
html=root/"index.html";sw=root/"sw.js"
s=js.read_text()
a=s.index("function alpRulerButton(){")
b=s.index("function alpMargins(){",a)
s=s[:a]+'''const alpHorizontalButtons=[],alpVerticalButtons=[];
function alpRulerButton(){
  const button=alpToggle("Lineal","⊢",()=>!P.hidden,()=>{P.hidden=!P.hidden;M.showRuler=!P.hidden;Me.setAttribute("aria-pressed",String(!P.hidden));for(const control of alpHorizontalButtons)control.setAttribute("aria-pressed",String(!P.hidden));r.change()});
  alpHorizontalButtons.push(button);return button;
}
function alpVerticalButton(){
  const button=alpToggle("Vertikales Lineal","↕",()=>!vertical.hidden,()=>{vertical.hidden=!vertical.hidden;M.showVerticalRuler=!vertical.hidden;for(const control of alpVerticalButtons)control.setAttribute("aria-pressed",String(!vertical.hidden));r.change()});
  alpVerticalButtons.push(button);return button;
}
'''+s[b:]
# Keep legacy ruler control in sync if used.
old='P.hidden=!P.hidden,Me.setAttribute(`aria-pressed`,String(!P.hidden))'
assert s.count(old)==1
s=s.replace(old,'P.hidden=!P.hidden,M.showRuler=!P.hidden,Me.setAttribute(`aria-pressed`,String(!P.hidden)),alpHorizontalButtons.forEach(control=>control.setAttribute("aria-pressed",String(!P.hidden))),r.change()')
s=s.replace('`0.1.26`','`0.1.27`').replace('"Version 0.1.26"','"Version 0.1.27"')
js.write_text(s)
renames={p.name:p.name.replace("-0126.","-0127.") for p in (js,css)}
for p in list(assets.glob("*.js"))+list(assets.glob("*.css"))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
data,count=re.subn(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-layout-0127-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],sw.read_text())
assert count==1;sw.write_text(data)
assert all((root/p).is_file() for p in json.loads(re.search(r"const files = (\[.*?\]);",data).group(1)))
print("AlpineOffice 0.1.27: synchronized ruler controls and offline cache verified.")
