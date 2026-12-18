from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0139.js'));css=next(assets.glob('index-*-0139.css'));docx=next(assets.glob('writer-docx-*-0139.js'));sw=root/'sw.js';html=root/'index.html';s=js.read_text();d=docx.read_text()
def dr(a,b):
 global d
 assert d.count(a)==1,(a,d.count(a))
 d=d.replace(a,b)
dr('if(para&&l_(para,"tab").length===2)', 'if(para&&[...para.children].filter(n=>n.localName==="r").reduce((sum,run)=>sum+l_(run,"tab").length,0)===2)')
# Reusable custom paragraph styles are represented as native Word styles rather than only direct formatting.
dr('style:r>6?`Heading`+r:void 0,outlineLevel:', 'style:/^alpine-style-[a-f0-9-]{36}$/.test(a.dataset.writerStyle||"")?a.dataset.writerStyle:r>6?`Heading`+r:void 0,outlineLevel:')
dr('paragraphStyles:s_.map(e=>({id:`Heading`+e,name:`heading `+e,basedOn:e<=9?`Heading6`:`Normal`,next:`Normal`,quickFormat:!0,paragraph:{outlineLevel:e<=9?e-1:void 0}}))', '''paragraphStyles:[...s_.map(e=>({id:`Heading`+e,name:`heading `+e,basedOn:e<=9?`Heading6`:`Normal`,next:`Normal`,quickFormat:!0,paragraph:{outlineLevel:e<=9?e-1:void 0}})),...alpNativeStyles(e)]''')
dr('async function S_(e){',r'''function alpNativeStyles(entries){const styles=new Map();for(const entry of entries)for(const st of Array.isArray(entry.data?.writerStyles)?entry.data.writerStyles:[]){if(!/^alpine-style-[a-f0-9-]{36}$/.test(st.id)||typeof st.name!=="string"||!/^#[0-9a-f]{6}$/i.test(st.color)||!(st.size>=6&&st.size<=96)||!(st.spacing>=.5&&st.spacing<=5))continue;styles.set(st.id,{id:st.id,name:st.name.slice(0,60),basedOn:"Normal",next:"Normal",quickFormat:true,run:{size:Math.round(st.size*2),color:st.color.slice(1),bold:!!st.bold},paragraph:{spacing:{line:Math.round(st.spacing*240),lineRule:"auto"}}})}return [...styles.values()]}
async function S_(e){''')
dr('const norm=t=>t.replace(/\s+/g," ").trim(),txt=p=>l_(p,"t").map(n=>n.textContent).join("");',r'''const importedStyles=new Map(),usedNames=new Set();for(const [id,style] of styleMap){if(importedStyles.size>=60)break;const own=/^alpine-style-[a-f0-9-]{36}$/.test(id||""),custom=["1","true","on"].includes(attr(style,"customStyle"));if(attr(style,"type")!=="paragraph"||(!own&&!custom))continue;const name=String(val(style,"name")||id).trim().slice(0,60);if(!name||usedNames.has(name.toLocaleLowerCase()))continue;const preview=document.createElement("p");for(const item of chain(id)){applyPara(preview,child(item,"pPr"));applyRun(preview,child(item,"rPr"))}const color=preview.style.color.match(/\d+/g)?.slice(0,3).map(v=>Number(v).toString(16).padStart(2,"0")).join("")||"172f47",rawSize=parseFloat(preview.style.fontSize)||12,spacing=Number(preview.style.lineHeight)||1.15;importedStyles.set(id,{id:own?id:"alpine-style-"+crypto.randomUUID(),name,size:Math.min(96,Math.max(6,rawSize)),color:"#"+color,bold:preview.style.fontWeight==="bold",spacing:Math.min(5,Math.max(.5,spacing))});usedNames.add(name.toLocaleLowerCase())}
 const norm=t=>t.replace(/\s+/g," ").trim(),txt=p=>l_(p,"t").map(n=>n.textContent).join("");''')
dr('styleId=val(pr,"pStyle")||"Normal";applyPara', 'styleId=val(pr,"pStyle")||"Normal";if(importedStyles.has(styleId))el.dataset.writerStyle=importedStyles.get(styleId).id;applyPara')
dr('if(al)cell.style.verticalAlign=al==="center"?"middle":al;}}}\n}', 'if(al)cell.style.verticalAlign=al==="center"?"middle":al;}}}\n return [...importedStyles.values()]\n}')
dr('await alpRestoreFormatting(t,i,o.content);let sections=', 'const importedStyles=await alpRestoreFormatting(t,i,o.content);let sections=')
dr('let d=sections[0],p={html:o.innerHTML};','let d=sections[0],p={html:o.innerHTML,writerStyles:importedStyles};')
s=s.replace('`0.1.39`','`0.1.40`').replace('"Version 0.1.39"','"Version 0.1.40"')
js.write_text(s);docx.write_text(d)
renames={p.name:p.name.replace('-0139.','-0140.') for p in (js,css,docx)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,docx):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0140-"+hashlib.sha256((s+d).encode()).hexdigest()[:10]+m[2],sw.read_text()))
