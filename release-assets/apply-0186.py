"""Align AlpinePDF's suite navigation with Writer, keeping the PDF page panel separate."""
import sys,re,hashlib
from pathlib import Path
root=Path(sys.argv[1]);assets=root/'assets'
js=next(assets.glob('index-*-0185.js'));css=next(assets.glob('index-*-0185.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.1.85`')==1
s=s.replace('yn=`0.1.85`','yn=`0.1.86`');js.write_text(s)
# The suite rail—not the PDF thumbnail sidebar—uses the same rules as Writer.
rules='''
/* AlpineOffice suite navigation: identical document rail in Writer and PDF. */
@media screen and (min-width:600px){
 .suite.suite-pdf{grid-template-columns:3.65rem minmax(0,1fr)}
 .suite-pdf>.sidebar{padding:.55rem .3rem}
 .suite-pdf>.sidebar .sidebar-brand{justify-content:center;padding:.3rem 0 .75rem}
 .suite-pdf>.sidebar .sidebar-brand span,.suite-pdf>.sidebar nav button span:last-child{display:none}
 .suite-pdf>.sidebar nav button{justify-content:center;width:100%;min-height:44px;padding:0}
}
@media screen and (min-width:600px) and (max-width:1366px){
 .suite.suite-pdf{display:grid}
 .suite-pdf>.sidebar{display:block}
 .suite-pdf>.sidebar nav{display:grid}
 .suite-pdf>.sidebar nav button span:first-child{display:block}
}
@media screen and (max-width:599px){
 .suite-pdf>.sidebar{padding-block:.2rem}
 .suite-pdf>.sidebar .sidebar-brand{display:none}
 .suite-pdf>.sidebar nav{flex-wrap:nowrap;overflow-x:auto}
 .suite-pdf>.sidebar nav button{flex:none}
}
@media screen and (max-width:700px){
 .suite.suite-pdf{display:flex;flex-direction:column}
 .suite.suite-pdf>main{flex:1;height:auto}
 .suite.suite-pdf>.sidebar{flex-shrink:0}
}
'''
css.write_text(css.read_text()+'\n'+rules)
renames={p.name:p.name.replace('-0185.','-0186.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"navigation-0186-"+hashlib.sha256((s+rules).encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
print('0.1.86 compact PDF suite navigation')
