from pathlib import Path
import sys,re,hashlib,json
root=Path(sys.argv[1]);assets=root/'assets';js,=assets.glob('index-*-0134.js');css,=assets.glob('index-*-0134.css');sw=root/'sw.js';html=root/'index.html';s=js.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
# Empty paragraphs before a forced break must not cause an additional automatic break.
rep(' for(const node of blocks){\n  if(node.hasAttribute("data-page-break")){force=true;continue}\n  let box=position(node);if(!box.height&&!node.textContent.trim())continue;', ''' const meaningful=node=>!!node.textContent.trim()||!!node.querySelector("img,table,svg,video,canvas,[data-alp-field]")||node.matches("img,table,svg,video,canvas");
 for(let idx=0;idx<blocks.length;idx++){const node=blocks[idx];
  if(node.hasAttribute("data-page-break")){force=true;continue}
  let box=position(node);if(!box.height&&!meaningful(node))continue;
  if(!force&&!meaningful(node)&&box.bottom>page*step+height-bottom){const next=blocks.slice(idx+1).find(n=>n.hasAttribute("data-page-break")||meaningful(n));if(next?.hasAttribute("data-page-break"))continue}''')
# Use actual per-character DOM rectangles; bound each text run to its browser-measured width.
rep('const b=range.getBoundingClientRect(),pos=rect(b);if(b.width>0&&b.height>0){','const candidates=[...range.getClientRects()].filter(b=>b.width>0&&b.height>0),b=candidates[0]||range.getBoundingClientRect(),pos=rect(b);if(b.width>0&&b.height>0){')
rep('ctx.fillText(run.text,run.x,baseline);','ctx.fillText(run.text,run.x,baseline,Math.max(1,run.w));')
# Rounded image style PDF raster clipping.
rep('ctx.drawImage(node,b.x,b.y,b.w,b.h);ctx.restore();','if(node.dataset.alpImageStyle==="rounded"){ctx.beginPath();ctx.roundRect(b.x,b.y,b.w,b.h,Math.min(8,b.w/2,b.h/2));ctx.clip()}ctx.drawImage(node,b.x,b.y,b.w,b.h);ctx.restore();')
s=s.replace('`0.1.34`','`0.1.35`').replace('"Version 0.1.34"','"Version 0.1.35"');js.write_text(s)
renames={p.name:p.name.replace('-0134.','-0135.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0135-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],sw.read_text()))
assert all((root/p).is_file() for p in json.loads(re.search(r"const files = (\[.*?\]);",sw.read_text()).group(1)))
