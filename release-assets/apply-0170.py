import sys,re,hashlib
from pathlib import Path
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0169.js'));css=next(assets.glob('index-*-0169.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
def rep(a,b):
 global s
 assert a in s,a[:150]
 s=s.replace(a,b,1)
# Invisible discretionary hyphens are not part of the searchable spelling.
# Map every normalized UTF-16 code unit back to the original DOM offset.
rep('function U(e){let t=[],n,r=document.createTreeWalker',r'''function alpSearchSegment(node,start){let text="",offsets=[];for(let j=0;j<node.data.length;j++){if(node.data[j]==="\u00ad")continue;offsets.push(j);text+=node.data[j]}return {node,start,end:start+text.length,text,offsets}}
function U(e){let t=[],n,r=document.createTreeWalker''')
rep(',n.segments.push({node:e,start:n.text.length,end:n.text.length+e.length}),n.text+=e.data',';let segment=alpSearchSegment(e,n.text.length);if(segment.text.length){n.segments.push(segment);n.text+=segment.text}')
rep('u.setStart(l[0].node,i-l[0].start);let d=l.at(-1);u.setEnd(d.node,s-d.start)','u.setStart(l[0].node,l[0].offsets[i-l[0].start]);let d=l.at(-1);u.setEnd(d.node,d.offsets[s-d.start-1]+1)')
# Semantic rules must use the same normalized text and exact DOM positions.
rep('const run=runs.at(-1),start=run.text.length;run.text+=node.data;run.nodes.push({node,start,end:run.text.length})','const run=runs.at(-1),seg=alpSearchSegment(node,run.text.length);if(seg.text.length){run.text+=seg.text;run.nodes.push(seg)}')
rep('range.setStart(a.node,start-a.start);range.setEnd(b.node,end-b.start);result.push({range,original:run.text.slice(start,end),replacement,label})','range.setStart(a.node,a.offsets[start-a.start]);range.setEnd(b.node,b.offsets[end-b.start-1]+1);result.push({range,original:run.text.slice(start,end),replacement,label})')
# Strg+G / F5 expected by the Easy4Me examination tasks.
rep('if(e.key==="F7"){e.preventDefault();alpCheckText();return}','if(e.key==="F7"){e.preventDefault();alpCheckText();return}if(e.key==="F5"||((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="g")){e.preventDefault();me(r,i,Tt);return}')
# Fix word counts too where soft-hyphens are split by Unicode word regexes (only where necessary via search normalization).
s=s.replace('`0.1.69`','`0.1.70`').replace('"Version 0.1.69"','"Version 0.1.70"');js.write_text(s)
renames={p.name:p.name.replace('-0169.','-0170.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-search-0170-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
