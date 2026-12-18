from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0152.js'));css=next(assets.glob('index-*-0152.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
a='t(r.title,()=>Gn(n),{"aria-current":n===Y?`page`:null})'
b='t(r.title,()=>Gn(n),{"aria-current":n===Y?`page`:null,title:r.title})'
assert s.count(a)==1
s=s.replace(a,b).replace('`0.1.52`','`0.1.53`').replace('"Version 0.1.52"','"Version 0.1.53"');js.write_text(s)
css.write_text(css.read_text()+'''
@media screen{
 .suite .doc-tabs{height:auto;min-height:28px;max-height:34px;flex-shrink:0;align-items:center;gap:4px;padding:2px 6px;border-bottom:1px solid var(--line);overflow-x:auto;overflow-y:hidden;scrollbar-width:thin}
 .suite .doc-tab{flex:0 0 auto;min-width:0;max-width:min(210px,42vw);padding:0 1px 0 0;border:1px solid transparent;border-radius:4px 4px 0 0;align-items:center;background:transparent;gap:0;min-height:23px}
 .suite .doc-tab[data-active=true]{background:var(--surface);border-color:var(--line);border-bottom-color:var(--module,var(--primary));box-shadow:inset 0 -2px var(--module,var(--primary))}
 .suite .doc-tab button{height:23px;min-height:23px;border:0;border-radius:3px;padding:0 7px;line-height:1.15;font-size:12px;font-weight:500;min-width:0;color:var(--muted)}
 .suite .doc-tab button:first-child{max-width:175px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1}
 .suite .doc-tab[data-active=true] button:first-child{color:var(--text);font-weight:600}
 .suite .doc-tab button:last-child{width:24px;min-width:24px;padding:0;flex-shrink:0;font-size:14px}
 .suite .doc-tab button:hover{background:color-mix(in srgb,var(--primary) 10%,var(--surface));color:var(--primary)}
 .suite .doc-tab button:focus-visible{outline:2px solid var(--primary);outline-offset:-2px}
 @media(pointer:coarse){.suite .doc-tabs{min-height:32px;max-height:38px}.suite .doc-tab button{height:28px;min-height:28px}.suite .doc-tab button:last-child{width:30px;min-width:30px}}
}
''')
renames={p.name:p.name.replace('-0152.','-0153.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0153-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],sw.read_text()))
