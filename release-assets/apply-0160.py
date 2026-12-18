from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0159.js'));css=next(assets.glob('index-*-0159.css'));docx=next(assets.glob('writer-docx-*-0159.js'));sw=root/'sw.js';html=root/'index.html';s=js.read_text();d=docx.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:150],s.count(a))
 s=s.replace(a,b)
# Use actual text-node ranges; browser execCommand otherwise normalizes away styled spans in some imported lists.
a=s.index('if(blocks.length===1){const normalized=document.createRange();')
b=s.index('\nreturn r.addEventListener',a)
s=s[:a]+'''const applied=[];for(const sub of slices.reverse()){const span=document.createElement("span");Object.assign(span.style,format.chars);sub.surroundContents(span);applied.unshift(span)}if(applied.length){const target=document.createRange();target.setStartBefore(applied[0]);target.setEndAfter(applied.at(-1));c(target);r.dispatchEvent(new Event("input",{bubbles:true}))}}'''+s[b:]
# Keep a single installed font name in document styles (the sanitiser validates individual names).
d=d.replace('if(fam)el.style.fontFamily=fam==="Calibri"?"Calibri, Carlito, Arial, sans-serif":fam==="Cambria"?"Cambria, Caladea, Georgia, serif":fam;','if(fam)el.style.fontFamily=fam;')
# Draw actual list markers as part of the PDF page; DOM text range measurements exclude ::marker.
rep('size:parseFloat(cs.fontSize)};runs.push(current)', 'size:parseFloat(cs.fontSize),listItem:node.parentElement.closest("li")};runs.push(current)')
rep('for(let page=0;page<flow.count;page++){','''const listMarkers=[],seenListItems=new Set();for(const run of runs){const li=run.listItem;if(!li||seenListItems.has(li)||!run.text.trim())continue;seenListItems.add(li);const style=getComputedStyle(li),type=style.listStyleType;if(type==="none")continue;const parent=li.parentElement,items=[...parent.children].filter(x=>x.tagName==="LI"),ordinal=Number(li.getAttribute("value")||0)||(Number(parent.getAttribute("start")||1)+items.indexOf(li)),letters=n=>{let a="";while(n>0){n--;a=String.fromCharCode(97+n%26)+a;n=Math.floor(n/26)}return a},roman=n=>{let a="";for(const [v,t] of [[1000,"M"],[900,"CM"],[500,"D"],[400,"CD"],[100,"C"],[90,"XC"],[50,"L"],[40,"XL"],[10,"X"],[9,"IX"],[5,"V"],[4,"IV"],[1,"I"]])while(n>=v&&a.length<30){a+=t;n-=v}return a},mark=li.dataset.writerListMarker||(parent.tagName==="OL"?(type.includes("alpha")||type.includes("latin")?(type.startsWith("upper")?letters(ordinal).toUpperCase():letters(ordinal)):type.includes("roman")?(type.startsWith("upper")?roman(ordinal):roman(ordinal).toLowerCase()):String(ordinal))+".":type==="circle"?"○":type==="square"?"▪":"•");listMarkers.push({run,mark})}
 for(let page=0;page<flow.count;page++){''')
rep('for(const run of runs){if(run.y+run.h<start||run.y>start+flow.height)continue;ctx.font=run.font;', '''for(const {run,mark} of listMarkers){const baseline=run.y+run.h/2+run.size*.34;if(baseline>=start&&baseline<start+flow.height){ctx.save();ctx.font=run.font;ctx.fillStyle=run.color;ctx.textBaseline="alphabetic";ctx.textAlign="right";ctx.fillText(mark,run.x-5,baseline);ctx.restore()}}
 for(const run of runs){if(run.y+run.h<start||run.y>start+flow.height)continue;ctx.font=run.font;''')
s=s.replace('`0.1.59`','`0.1.60`').replace('"Version 0.1.59"','"Version 0.1.60"');js.write_text(s);docx.write_text(d)
renames={p.name:p.name.replace('-0159.','-0160.') for p in (js,css,docx)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,docx):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0160-"+hashlib.sha256((s+d).encode()).hexdigest()[:10]+m[2],sw.read_text()))
