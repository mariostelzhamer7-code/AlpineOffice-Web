from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0160.js'));css=next(assets.glob('index-*-0160.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:150],s.count(a))
 s=s.replace(a,b)
# Floats escape the height of their paragraph. Account for their actual bounds before assigning a page.
rep('const position=node=>{let b=node.getBoundingClientRect(),a=rect();return {top:(b.top-a.top)/scale,bottom:(b.bottom-a.top)/scale,height:b.height/scale}};', '''const position=node=>{let b=node.getBoundingClientRect(),a=rect(),extent=b.bottom;for(const image of node.querySelectorAll("img")){const cs=getComputedStyle(image);if(cs.cssFloat!=="none"||cs.position!=="absolute"&&image.hasAttribute("data-alp-wrap"))extent=Math.max(extent,image.getBoundingClientRect().bottom)}return {top:(b.top-a.top)/scale,bottom:(extent-a.top)/scale,height:(extent-b.top)/scale}};''')
rep('const protectedEnd=keepHeading?Math.max(box.bottom,position(nextBlock).top+minimumNext):box.bottom;', '''const nextHasFloat=keepHeading&&[...nextBlock.querySelectorAll("img")].some(img=>getComputedStyle(img).cssFloat!=="none");const protectedEnd=keepHeading?Math.max(box.bottom,nextHasFloat?position(nextBlock).bottom:position(nextBlock).top+minimumNext):box.bottom;''')
s=s.replace('`0.1.60`','`0.1.61`').replace('"Version 0.1.60"','"Version 0.1.61"');js.write_text(s)
renames={p.name:p.name.replace('-0160.','-0161.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0161-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],sw.read_text()))
