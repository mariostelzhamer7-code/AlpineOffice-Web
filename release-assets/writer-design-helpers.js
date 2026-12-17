/* Document-wide design controls; stored with the writer document. */
const alpDesignSets=[
  {id:"alpine",label:"Alpin",family:"Arial",accent:"#245687",spacing:1.15},
  {id:"modern",label:"Modern",family:"Calibri",accent:"#007d83",spacing:1.2},
  {id:"classic",label:"Klassisch",family:"Georgia",accent:"#70482d",spacing:1.3},
  {id:"compact",label:"Kompakt",family:"Arial",accent:"#334155",spacing:1.05},
  {id:"elegant",label:"Elegant",family:"Cambria",accent:"#623a78",spacing:1.25}
];
const alpColor = value => typeof value==="string" && /^#[0-9a-f]{6}$/i.test(value);
const alpCurrentDesign=()=>alpDesignSets.find(set=>set.id===M.designPreset)||alpDesignSets[0];
function alpButton(label,icon,action,cls=""){
  return e("button",{type:"button",class:"writer-tile alp-ribbon-button "+cls,title:h(label),"aria-label":h(label),onmousedown:ev=>ev.preventDefault(),onclick:action},e("span",{class:"writer-tile-icon","aria-hidden":"true"},icon),e("span",{class:"alp-ribbon-caption"},h(label)));
}
function alpApplyPage(target){
  if(alpColor(M.designPageColor))target.style.backgroundColor=M.designPageColor;
  else target.style.removeProperty("background-color");
  if(alpColor(M.designPageBorder)){
    target.style.setProperty("--alp-page-border", M.designPageBorder);
    target.classList.add("alp-page-bordered");
  }else{
    target.style.removeProperty("--alp-page-border");
    target.classList.remove("alp-page-bordered");
  }
  if(Number.isFinite(M.designSpacing)&&M.designSpacing>=1&&M.designSpacing<=2)target.style.lineHeight=String(M.designSpacing);
  else target.style.removeProperty("line-height");
}
function alpApplyDesign(set, changes={}){
  const accent=changes.accent||set.accent, spacing=changes.spacing||set.spacing;
  const family=changes.family||set.family;
  M.designPreset=set.id;
  M.designAccent=accent;
  M.designSpacing=spacing;
  M.defaultFont={family,points:M.defaultFont?.points||12};
  const sizes=[26,20,17,15,14,12,11,11,10,15,12,11];
  const styles={body:{size:M.defaultFont.points,color:"#202020",bold:false,spacing},compact:{size:M.defaultFont.points,color:"#202020",bold:false,spacing:1},title:{size:30,color:accent,bold:true,spacing},subtitle:{size:17,color:accent,bold:false,spacing},quote:{size:12,color:accent,bold:false,spacing}};
  sizes.forEach((size,index)=>styles["heading-"+(index+1)]={size,color:accent,bold:true,spacing});
  M.writerPresetStyles={...M.writerPresetStyles,...styles};
  for(const node of i.querySelectorAll("p,div,h1,h2,h3,h4,h5,h6,blockquote")){
    if(node.closest('[contenteditable="false"],[data-writer-style]') || (node.tagName==="DIV"&&node.querySelector("p,div,h1,h2,h3,h4,h5,h6,blockquote"))) continue;
    const key=qe(node);
    if(key && (key!=="body"||node.hasAttribute("data-writer-preset")))Je(node,key,M);
  }
  ut(i,M.defaultFont);
  alpApplyPage(i);
  E.value=family;
  i.dispatchEvent(new Event("input"));
  r.change();
}
function alpDesignCard(set,close=false){
  return e("button",{type:"button",class:"alp-design-card",title:h(set.label),"aria-label":h("Design")+" "+h(set.label),style:"--design-color:"+set.accent+";--design-font:"+set.family,onmousedown:ev=>ev.preventDefault(),onclick:()=>{if(close)r.close();alpApplyDesign(set)}},e("span",{class:"alp-design-preview","aria-hidden":"true"},e("strong",{},"Aa"),e("span",{},"Überschrift"),e("i"),e("i"),e("i")),e("span",{class:"alp-design-name"},h(set.label)));
}
function alpDesignChooser(){
  r.show(h("Designs"),e("div",{class:"alp-design-list"},alpDesignSets.map(set=>alpDesignCard(set,true))));
}
function alpChangeDesign(field,value){
  let set=alpCurrentDesign();
  alpApplyDesign(set,{family:M.defaultFont?.family||set.family,accent:alpColor(M.designAccent)?M.designAccent:set.accent,spacing:M.designSpacing||set.spacing,[field]:value});
}
function alpChoice(label,choices,action){
  r.show(h(label),e("div",{class:"writer-choice-list alp-option-list"},choices.map(([value,name])=>e("button",{type:"button",onclick:()=>{r.close();action(value)}},h(name)))));
}
function alpFontChooser(){alpChoice("Schriftarten",Kt.map(f=>[f,f]),f=>alpChangeDesign("family",f))}
function alpColorChooser(){
  const colors=[["#245687","Alpin – Blau"],["#007d83","Modern – Türkis"],["#70482d","Klassisch – Braun"],["#623a78","Elegant – Violett"],["#334155","Neutral – Grau"],["#202020","Schwarz"]];
  alpChoice("Designfarben",colors,color=>alpChangeDesign("accent",color));
}
function alpSpacingChooser(){alpChoice("Zeilenabstand",[[1,"Einfach"],[1.15,"Normal (1,15)"],[1.5,"1,5 Zeilen"],[2,"Doppelt"]],spacing=>alpChangeDesign("spacing",spacing))}
function alpPageChooser(border=false){
  const field=border?"designPageBorder":"designPageColor";
  const label=border?"Seitenrahmen":"Seitenfarbe";
  const fieldInput=e("input",{type:"color",value:alpColor(M[field])?M[field]:border?"#245687":"#ffffff","aria-label":h(label)});
  function apply(value){if(value)M[field]=value;else delete M[field];alpApplyPage(i);r.change();r.close()}
  r.show(h(label),e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();apply(fieldInput.value)}},e("label",{},h(label),fieldInput),e("button",{type:"submit",class:"primary"},h("Bestätigen")),e("button",{type:"button",onclick:()=>apply(null)},h(border?"Kein Rahmen":"Keine Farbe"))));
}
function alpSymbolChooser(){
  const range=U();
  r.show(h("Symbol"),e("div",{class:"alp-symbol-grid"},Array.from("©®™€£¥§¶°±×÷≠≤≥µΩαβγπ√∞•→←↑↓✓★☆").map(symbol=>e("button",{type:"button","aria-label":symbol,onclick:()=>{r.close();p("insertText",symbol,range)}},symbol))));
}
alpApplyPage(i);
