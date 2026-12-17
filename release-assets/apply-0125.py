"""Reproducible extended-tab refinement overlay for the 0.1.24 web build."""
from pathlib import Path
import hashlib, json, re, sys

root = Path(sys.argv[1])
overlay = Path(sys.argv[2]).read_text(encoding="utf-8")
assets = root / "assets"
html = root / "index.html"
sw = root / "sw.js"
css, = assets.glob("index-*-0124.css")
js, = assets.glob("index-*-0124.js")
assert js.read_text().count("`0.1.24`") == 1
css.write_text(css.read_text() + "\n" + overlay, encoding="utf-8")
source=js.read_text().replace("`0.1.24`", "`0.1.25`")
source=source.replace('"Version 0.1.24"','"Version 0.1.25"')
old='const size=formats[data.paperSize]||formats.A4;'
assert source.count(old)==1
source=source.replace(old,'const size=Object.hasOwn(formats,data.paperSize)?formats[data.paperSize]:formats.A4;')
old='printFormat:()=>i.dataset.orientation===`landscape`?h(`A4 · Querformat`):h(`A4 · Hochformat`)'
new='printFormat:()=> (["A4","A5","Letter","Legal"].includes(M.paperSize)?M.paperSize:"A4")+" · "+h(i.dataset.orientation===`landscape`?`Querformat`:`Hochformat`)'
assert source.count(old)==1
source=source.replace(old,new)
js.write_text(source, encoding="utf-8")
renames = {p.name: p.name.replace("-0124.", "-0125.") for p in (css, js)}
for path in list(assets.glob("*.js")) + list(assets.glob("*.css")) + [html, sw]:
    data = path.read_text(encoding="utf-8")
    new = data
    for old, replaced in renames.items():
        new = new.replace(old, replaced)
    if new != data:
        path.write_text(new, encoding="utf-8")
for p in (css, js):
    p.rename(p.with_name(renames[p.name]))
data, count = re.subn(r"(const cacheName = prefix \+ ')[^']+(')", lambda m: m[1]+"writer-tabs-0125-"+hashlib.sha256(overlay.encode()).hexdigest()[:10]+m[2], sw.read_text())
assert count == 1
sw.write_text(data, encoding="utf-8")
cache_files = json.loads(re.search(r"const files = (\[.*?\]);", data).group(1))
assert all((root / p).is_file() for p in cache_files)
assert all(old not in html.read_text() for old in renames)
assert all((assets / replacement).is_file() for replacement in renames.values())
print("AlpineOffice 0.1.25: extended-tab refinement, versioned bundles, verified offline resources.")
