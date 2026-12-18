from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0154.js'));css=next(assets.glob('index-*-0154.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
a='function A(e){s=e;let n=e===`Datei`?f:C[e];'
assert s.count(a)==1
# Groups created once by Writer render; on reselect, restore original controls before compacting again.
s=s.replace(a,'''function alpCompactInsert(){
 if(typeof HTMLElement.prototype.showPopover!=="function")return;
 const config={"Tabellen":{keep:1,label:"Tabellenwerkzeuge"},"Illustrationen":{keep:1,label:"Bildwerkzeuge"},"Kopf- und Fußzeile":{keep:1,label:"Weitere Seitenfelder"},"Text":{keep:2,label:"Weitere Textfunktionen"},"Symbole":{keep:2,label:"Weitere Zeichen"},"Seiten":{keep:2,label:"Weitere Seiten"},"Links":{keep:1,label:"Textmarken"}};
 for(const group of o.querySelectorAll(".writer-group")){
  const conf=config[group.dataset.group];if(!conf)continue;
  const controls=group.querySelector(".writer-group-controls");if(!controls||controls.querySelector(".alp-insert-more"))continue;
  const buttons=[...controls.children];if(buttons.length<=conf.keep+1)continue;
  const pop=e("div",{class:"alp-insert-popover",popover:"auto",role:"group","aria-label":conf.label});
  const more=e("button",{type:"button",class:"writer-tile alp-insert-more",title:conf.label,"aria-label":conf.label,"aria-expanded":"false",onmousedown:event=>event.preventDefault(),onclick:()=>{
   if(pop.matches(":popover-open")){pop.hidePopover();return}
   pop.showPopover();const r=more.getBoundingClientRect(),p=pop.getBoundingClientRect();pop.style.left=Math.max(8,Math.min(r.left,innerWidth-p.width-8))+"px";pop.style.top=Math.max(8,Math.min(r.bottom+3,innerHeight-p.height-8))+"px";
  }},e("span",{class:"writer-tile-icon","aria-hidden":"true"},"⋯"),e("span",{},conf.label+" ▾"));
  for(const btn of buttons.slice(conf.keep))pop.append(btn);
  pop.addEventListener("toggle",()=>more.setAttribute("aria-expanded",String(pop.matches(":popover-open"))));
  pop.addEventListener("click",ev=>{if(ev.target.closest("button"))pop.hidePopover()},true);
  controls.append(more,pop);group.classList.add("alp-compact-insert-group")
 }
}
function A(e){s=e;let n=e===`Datei`?f:C[e];''')
a='y?b(n):n)),_.replaceChildren'
b='y?b(n):n)),y&&e==="Einfügen"&&alpCompactInsert(),_.replaceChildren'
assert s.count(a)==1;s=s.replace(a,b)
s=s.replace('`0.1.54`','`0.1.55`').replace('"Version 0.1.54"','"Version 0.1.55"');js.write_text(s)
css.write_text(css.read_text()+'''
@media screen{
 .suite.suite-writer .writer-toolbar[data-writer-tab="Einfügen"] .alp-compact-insert-group .writer-group-controls{grid-template-columns:max-content;grid-template-rows:repeat(3,var(--ribbon-row));grid-auto-flow:row;grid-auto-columns:max-content}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Einfügen"] .alp-compact-insert-group .writer-group-controls>.alp-large{grid-row:span 2;grid-column:auto;width:auto;min-width:65px;white-space:normal}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Einfügen"] .alp-compact-insert-group .writer-group-controls>.alp-insert-more{grid-row:auto;grid-column:auto;font-size:12px}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Einfügen"] .alp-insert-popover{position:fixed;inset:auto;margin:0;padding:5px;border:1px solid var(--line);border-radius:8px;box-shadow:0 6px 20px #0003;background:var(--surface);color:var(--text);min-width:180px;max-width:calc(100vw - 16px);max-height:min(65vh,420px);overflow:auto;zoom:1;z-index:100}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Einfügen"] .alp-insert-popover:popover-open{display:flex;flex-direction:column;gap:2px;align-items:stretch}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Einfügen"] .alp-insert-popover button{display:flex;min-height:28px;max-width:none;white-space:normal;width:100%;text-align:left;justify-content:flex-start;align-items:center;font-size:13px;padding:4px 8px;gap:8px}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Einfügen"] .alp-insert-popover .writer-tile-icon{font-size:16px}
}
''')
renames={p.name:p.name.replace('-0154.','-0155.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0155-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],sw.read_text()))
