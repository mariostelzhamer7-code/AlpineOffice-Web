"""Small, reproducible dashboard-only patch for the published 0.1.17 package."""
from pathlib import Path
import hashlib, json, re, shutil, sys

root = Path(sys.argv[1])
clean = Path(sys.argv[2])
assets = root / "assets"
html = root / "index.html"
sw = root / "sw.js"
main_css = list(assets.glob("index-*.css"))
main_js = list(assets.glob("index-*.js"))
assert len(main_css) == len(main_js) == 1
css, js = main_css[0], main_js[0]
original_css = css.read_text(encoding="utf-8")
original_js = js.read_text(encoding="utf-8")
assert original_css.count("alpen.webp") == 1
assert original_js.count("`0.1.17`") == 1
shutil.copyfile(clean, assets / "alpen.webp")
# Use new URLs for the components changed by this patch, so ordinary HTTP
# caching cannot keep old content with the same filename.
shutil.copyfile(clean, assets / "alpen-clean.webp")
css.write_text(original_css.replace("alpen.webp", "alpen-clean.webp"), encoding="utf-8")
js.write_text(original_js.replace("`0.1.17`", "`0.1.18`"), encoding="utf-8")
renames = {p.name: p.stem + "-0118" + p.suffix for p in (css, js)}
# Rename only the main CSS and JS chunks, updating all module imports and
# the service worker's resource list consistently.
for path in list(assets.glob("*.js")) + list(assets.glob("*.css")) + [html, sw]:
    data = path.read_text(encoding="utf-8")
    new = data
    for old, replaced in renames.items():
        new = new.replace(old, replaced)
    if new != data:
        path.write_text(new, encoding="utf-8")
for p in (css, js):
    p.rename(p.with_name(renames[p.name]))
data = sw.read_text(encoding="utf-8")
data, count = re.subn(r"(const cacheName = prefix \+ ')[^']+(')", lambda m: m[1]+ "dashboard-0118-" + hashlib.sha256(clean.read_bytes()).hexdigest()[:10]+m[2], data)
assert count == 1
data, count = re.subn(r'("assets/alpen.webp")', r'\1,"assets/alpen-clean.webp"', data)
assert count == 1
sw.write_text(data, encoding="utf-8")
cache_files = json.loads(re.search(r"const files = (\[.*?\]);", data).group(1))
assert all((root / p).is_file() for p in cache_files)
assert all(old not in html.read_text() for old in renames)
assert all((assets / replacement).is_file() for replacement in renames.values())
assert (assets / "alpen-clean.webp").read_bytes() == clean.read_bytes()
print("AlpineOffice 0.1.18: clean banner, fresh bundle URLs, verified offline resources.")
