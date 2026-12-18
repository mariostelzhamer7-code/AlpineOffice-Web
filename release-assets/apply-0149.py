from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0148.js'));css=next(assets.glob('index-*-0148.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
a='function alpZoomControls(){const button='
b='''function alpZoomControls(){requestAnimationFrame(()=>{const main=_e.closest("main"),footer=main?.querySelector(":scope > footer"),status=main?.querySelector(".statusbar");if(!footer||!status)return;const position=()=>{if(!status.isConnected){observer.disconnect();return}status.style.setProperty("--alp-footer-height",footer.getBoundingClientRect().height+"px")};const observer=new ResizeObserver(position);observer.observe(footer);position()});const button='''
assert s.count(a)==1
s=s.replace(a,b).replace('1 offene Absatzänderungen','1 offene Absatzänderung')
s=s.replace('changed.length+" offene Absatzänderungen"','changed.length+(changed.length===1?" offene Absatzänderung":" offene Absatzänderungen")')
s=s.replace('`0.1.48`','`0.1.49`').replace('"Version 0.1.48"','"Version 0.1.49"');js.write_text(s)
css.write_text(css.read_text()+'''
@media screen{.suite-writer .workspace>.statusbar{position:sticky;bottom:calc(var(--alp-footer-height,42px) + env(safe-area-inset-bottom,0px));z-index:5;min-height:34px;padding:.2rem .65rem;gap:.45rem;background:var(--surface);box-shadow:0 -1px 5px #25344716}.suite-writer .statusbar .alp-status-zoom{min-height:26px}.suite-writer .statusbar .alp-status-zoom button:focus-visible{outline:2px solid #2467a8;outline-offset:1px}}
''')
renames={p.name:p.name.replace('-0148.','-0149.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0149-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],sw.read_text()))
