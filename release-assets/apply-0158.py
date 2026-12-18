from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0157.js'));css=next(assets.glob('index-*-0157.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
s=s.replace('`0.1.57`','`0.1.58`').replace('"Version 0.1.57"','"Version 0.1.58"');js.write_text(s)
css.write_text(css.read_text()+'''
@media screen{
 .suite.suite-writer .writer-toolbar[data-writer-tab="Hilfe"]:not([data-writer-tab="Datei"]):not([data-writer-tab="Start"]) .writer-group-controls{
  grid-template-rows:73px!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
  grid-auto-flow:row!important;justify-content:stretch!important;justify-items:stretch!important;
  width:100%;gap:8px;
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab="Hilfe"]:not([data-writer-tab="Datei"]):not([data-writer-tab="Start"]) .writer-group-controls>button:is(.alp-large,:not(.alp-large)){
  grid-row:1 / span 1!important;grid-column:auto!important;
  align-self:stretch!important;min-width:0!important;max-width:none!important;
  flex-direction:column!important;justify-content:center!important;align-items:center!important;
 }
}
''')
renames={p.name:p.name.replace('-0157.','-0158.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0158-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],sw.read_text()))
