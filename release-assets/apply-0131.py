from pathlib import Path
import sys,re,hashlib,json
root=Path(sys.argv[1]); assets=root/'assets'; js,=assets.glob('index-*-0130.js'); css,=assets.glob('index-*-0130.css'); docx,=assets.glob('writer-docx-*.js'); html=root/'index.html'; sw=root/'sw.js'
s=js.read_text(); d=docx.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
def dr(a,b):
 global d
 assert d.count(a)==1,(a,d.count(a));d=d.replace(a,b)
# Sanitizer: only bounded safe cell sizes, colors and border properties, character styles and author fields.
rep('let t=e.tagName===`IMG`?e.getAttribute(`src`):null','''const cell=/^(TD|TH)$/.test(e.tagName),cellStyle=cell?{width:e.style.width,border:e.style.border,verticalAlign:e.style.verticalAlign}:null,span=cell?Math.min(20,Math.max(1,e.colSpan||1)):1,rowSpan=cell?Math.min(100,Math.max(1,e.rowSpan||1)):1,authorField=e.tagName==="SPAN"&&["author","title","subject","keywords"].includes(e.dataset.alpField)?e.dataset.alpField:"",extra={fontStyle:e.style.fontStyle,fontWeight:e.style.fontWeight,textDecorationLine:e.style.textDecorationLine};
let t=e.tagName===`IMG`?e.getAttribute(`src`):null''')
rep('Ke(e,b,x),Re(e,S),e.tagName===`FONT`','''Ke(e,b,x),Re(e,S),cell&&(Ot(cellStyle.width)&&(e.style.width=cellStyle.width),/^([0-9.]+px) (solid|double|dotted|dashed) (rgb\\([0-9, ]+\\)|#[0-9a-f]{6})$/i.test(cellStyle.border)&&parseFloat(cellStyle.border)<=12&&(e.style.border=cellStyle.border),["top","middle","bottom"].includes(cellStyle.verticalAlign)&&(e.style.verticalAlign=cellStyle.verticalAlign),span>1&&(e.colSpan=span),rowSpan>1&&(e.rowSpan=rowSpan)),["normal","italic"].includes(extra.fontStyle)&&(e.style.fontStyle=extra.fontStyle),["normal","bold"].includes(extra.fontWeight)&&(e.style.fontWeight=extra.fontWeight),["none","underline","line-through"].includes(extra.textDecorationLine)&&(e.style.textDecorationLine=extra.textDecorationLine),authorField&&(e.dataset.alpField=authorField,e.setAttribute("contenteditable","false")),e.tagName===`FONT`''')
# Formatted paste, retain local fallback when OS clipboard inaccessible.
rep('onpaste:e=>{e.preventDefault(),document.execCommand(`insertText`,!1,e.clipboardData.getData(`text/plain`))}','onpaste:e=>{e.preventDefault();const html=e.clipboardData.getData("text/html");html?document.execCommand("insertHTML",false,G(html)):document.execCommand("insertText",false,e.clipboardData.getData("text/plain"))}')
rep('c(t),document.execCommand(e)||n.notice(h(`Verwende das Tastenkürzel für die Zwischenablage.`));return','''c(t);d();if(!document.execCommand(e)){if(e==="cut")a("delete",null,t);n.notice(h("In AlpineWriter-Zwischenablage gespeichert."))}return''')
rep('let a=t.cloneRange();navigator.clipboard?.readText().then(e=>{r.isConnected&&r.contains(a.commonAncestorContainer)&&e&&(c(a),document.execCommand(`insertText`,!1,e))}).catch(()=>n.notice(h(`Einfügen ist über Strg/Cmd + V verfügbar.`))),navigator.clipboard||n.notice(h(`Einfügen ist über Strg/Cmd + V verfügbar.`))','''let target=t.cloneRange();const local=()=>{if(g[0]&&r.contains(target.commonAncestorContainer))a(g[0].html?"insertHTML":"insertText",g[0].html||g[0].text,target);else n.notice("Einfügen ist über Strg/Cmd + V verfügbar.")};if(!navigator.clipboard?.readText){local();return}f().then(item=>{if(!r.contains(target.commonAncestorContainer))return;if(item.html||item.text)a(item.html?"insertHTML":"insertText",item.html||item.text,target);else local()}).catch(local)''')
# Format painter copies paragraph properties as well as character styling. Explicit second click works for touch/keyboard.
start=s.index('let S,C=u(`Format übertragen`');end=s.index('return r.addEventListener(`pointerup`,w)',start)
s=s[:start]+'''let S,C=u("Format übertragen","◈",()=>{if(S){w(true);return}let range=i();if(!range)return;let node=range.startContainer.nodeType===1?range.startContainer:range.startContainer.parentElement,block=node.closest("p,div,h1,h2,h3,h4,h5,h6,li,blockquote"),style=getComputedStyle(node),bs=block?getComputedStyle(block):style;
const point=v=>Math.round(parseFloat(v)*.75*100)/100;
S={source:block,tag:block?.tagName,chars:{fontFamily:style.fontFamily.split(",")[0].replace(/['"]/g,"").trim(),fontSize:point(style.fontSize)+"pt",fontWeight:Number(style.fontWeight)>=600?"bold":"normal",fontStyle:style.fontStyle==="italic"?"italic":"normal",color:style.color,textDecorationLine:style.textDecorationLine.includes("underline")?"underline":style.textDecorationLine.includes("line-through")?"line-through":"none"},paragraph:{textAlign:bs.textAlign,backgroundColor:block?.style.backgroundColor||"",marginTop:point(bs.marginTop)+"pt",marginBottom:point(bs.marginBottom)+"pt",marginLeft:(parseFloat(bs.marginLeft)*2.54/96)+"cm",marginRight:(parseFloat(bs.marginRight)*2.54/96)+"cm",textIndent:(parseFloat(bs.textIndent)*2.54/96)+"cm",lineHeight:Number.isFinite(parseFloat(bs.lineHeight))?String(Math.round(parseFloat(bs.lineHeight)/parseFloat(bs.fontSize)*100)/100):""},preset:block?.dataset.writerPreset,custom:block?.dataset.writerStyle};
C.setAttribute("aria-pressed","true");n.notice("Zieltext markieren oder in Zielabsatz klicken und Formatpinsel erneut drücken.")});C.setAttribute("aria-pressed","false");
function w(force=false){let range=i();if(!S||!range||range.collapsed&&force!==true)return;let format=S;S=void 0;C.setAttribute("aria-pressed","false");const blocks=L(r,range);let whole=range.collapsed||blocks.length>1||blocks.length===1&&range.toString().trim()===blocks[0].textContent.trim();
if(whole&&blocks.length){for(let block of blocks){if(format.tag&&/^H[1-6]$|^P$|^BLOCKQUOTE$/.test(format.tag)&&block.tagName!==format.tag&&!block.closest("li")){const replacement=document.createElement(format.tag);replacement.append(...block.childNodes);block.replaceWith(replacement);block=replacement}Object.assign(block.style,format.paragraph,format.chars);for(const child of block.querySelectorAll("span,font,b,strong,i,em,u,s,strike")){child.removeAttribute("style");if(child.tagName==="FONT")child.removeAttribute("face"),child.removeAttribute("size"),child.removeAttribute("color");if(!["SPAN","FONT"].includes(child.tagName))child.replaceWith(...child.childNodes)}if(format.preset)block.dataset.writerPreset=format.preset;else delete block.dataset.writerPreset;if(format.custom)block.dataset.writerStyle=format.custom;else delete block.dataset.writerStyle;}r.dispatchEvent(new Event("input"));return}
if(range.collapsed)return;
c(range);const span=document.createElement("span");Object.assign(span.style,format.chars);span.append(range.cloneContents());for(let el of span.querySelectorAll("span,font,b,strong,i,em,u,s,strike"))el.replaceWith(...el.childNodes);a("insertHTML",span.outerHTML,range)}
''' + s[end:]
# avoid stale range by using live V instead of U for format painter / clipboard
rep('=_(r,i,U,p,G),Ye','=_(r,i,V,p,G),Ye')
rep('paper.style.columnGap="1cm";','paper.style.columnGap="1cm";paper.style.hyphens=data.alpHyphenation===true?"auto":"manual";paper.style.webkitHyphens=paper.style.hyphens;')
rep('`alpWatermark`,`alpPageNumber`];','`alpWatermark`,`alpPageNumber`,`alpHyphenation`,`alpProperties`,`alpFooterAuthor`];')
rep('function Ee(){de(i,!!M.numberedHeadings),St(i);alpRenderNotes(i);','function Ee(){de(i,!!M.numberedHeadings),St(i);alpRenderNotes(i);alpRefreshFields(i);')
rep('function ie(){N.textContent=M.header||``,re.textContent=M.footer||``','function ie(){N.textContent=M.header||``,re.textContent=alpFooterText()')
rep('band("tfoot","bottom",M.footer)','band("tfoot","bottom",alpFooterText())')
rep('M.footer&&t.append(e(`div`,{class:`writer-preview-band`},M.footer))','alpFooterText()&&t.append(e(`div`,{class:`writer-preview-band`},alpFooterText()))')
rep('let Ht={Start:', '''function alpFooterText(){return [M.footer,M.alpFooterAuthor?String(M.alpProperties?.author||""):null].filter(Boolean).join(" · ")}
function alpRefreshFields(target){for(const node of target.querySelectorAll("span[data-alp-field]")){const value=String(M.alpProperties?.[node.dataset.alpField]||"");if(node.textContent!==value)node.textContent=value}}
function alpProperties(){
 const fields=[["author","Autor"],["title","Titel"],["subject","Betreff"],["keywords","Schlüsselwörter"],["description","Beschreibung"]];
 const controls=fields.map(([key,label])=>({key,label,input:e("input",{"aria-label":label,maxlength:250,value:M.alpProperties?.[key]||""})}));
 const foot=e("input",{type:"checkbox",checked:!!M.alpFooterAuthor});
 r.show("Dokumenteigenschaften",e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();M.alpProperties=Object.fromEntries(controls.map(({key,input})=>[key,input.value.trim()]));M.alpFooterAuthor=foot.checked;alpRefreshFields(i);ie();i.dispatchEvent(new Event("input"));r.close()}},...controls.map(({label,input})=>e("label",{},label,input)),e("label",{class:"alp-check-row"},foot,"Autor als Feld in der Fußzeile anzeigen"),e("button",{type:"submit",class:"primary"},"Speichern")));
}
function alpInsertProperty(){
 const range=V();alpChoice("Dokumentfeld einfügen",[["author","Autor"],["title","Titel"],["subject","Betreff"],["keywords","Schlüsselwörter"]],key=>{if(!M.alpProperties?.[key]){r.notice("Bitte zuerst Dokumenteigenschaften ausfüllen.");return}p("insertHTML",e("span",{"data-alp-field":key,contenteditable:"false"},M.alpProperties[key]).outerHTML,range)});
}
function alpHyphenation(){
 alpChoice("Silbentrennung",[["off","Keine"],["auto","Automatisch (Dokumentsprache)"]],value=>{M.alpHyphenation=value==="auto";j();r.change();r.notice(M.alpHyphenation?"Automatische Silbentrennung aktiv; Anzeige abhängig vom Wörterbuch des Browsers.":"Automatische Silbentrennung deaktiviert.")})
}
function alpTableFormat(){
 const table=alpSelectedTable();if(!table)return;
 const range=V(),node=range.startContainer.nodeType===1?range.startContainer:range.startContainer.parentElement,cell=node.closest("td,th");if(!cell)return;
 const scope=e("select",{"aria-label":"Anwenden auf"},...["Zelle","Zeile","Spalte","Gesamte Tabelle","Erste Zeile"].map((label,index)=>e("option",{value:index},label)));
 const width=e("input",{type:"number",min:.2,max:25,step:.1,placeholder:"Unverändert","aria-label":"Spaltenbreite (cm)",value:parseFloat(cell.style.width)||""});
 const fill=e("input",{type:"color",value:"#d9e8f7","aria-label":"Zellfarbe"}),fillCheck=e("input",{type:"checkbox"}),border=e("input",{type:"color",value:"#315d85","aria-label":"Rahmenfarbe"}),borderCheck=e("input",{type:"checkbox"}),weight=e("input",{type:"number",min:0,max:6,step:.5,value:1,"aria-label":"Rahmenstärke (px)"});
 const align=e("select",{"aria-label":"Vertikale Ausrichtung"},... [["","Unverändert"],["top","Oben"],["middle","Mittig"],["bottom","Unten"]].map(([value,label])=>e("option",{value},label)));
 const rows=[...table.rows];
 r.show("Tabellenformatierung",e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();const targets=[()=>[cell],()=>[...cell.parentElement.cells],()=>rows.map(row=>row.cells[cell.cellIndex]).filter(Boolean),()=>rows.flatMap(row=>[...row.cells]),()=>[...rows[0].cells]][Number(scope.value)]();if(!table.isConnected)return;if(width.value)for(const row of rows){const col=row.cells[cell.cellIndex];if(col)col.style.width=width.valueAsNumber+"cm"}for(const target of targets){if(fillCheck.checked)target.style.backgroundColor=fill.value;if(borderCheck.checked)target.style.border=weight.valueAsNumber+"px solid "+border.value;if(align.value)target.style.verticalAlign=align.value}i.dispatchEvent(new Event("input"));r.close()}},e("label",{},"Anwenden auf",scope),e("label",{},"Breite der ausgewählten Spalte (cm)",width),e("label",{class:"alp-check-row"},fillCheck,"Zellfarbe ändern",fill),e("label",{class:"alp-check-row"},borderCheck,"Rahmen ändern",border),e("label",{},"Rahmenstärke (px)",weight),e("label",{},"Vertikale Ausrichtung",align),e("button",{type:"submit",class:"primary"},"Anwenden")));
}
function alpMoveImage(){
 if(!s?.isConnected){r.notice("Wähle zuerst ein Bild aus.");return}const image=s;const range=V();if(!range){r.notice("Kein Textziel ausgewählt.");return}
 const blocks=[...i.querySelectorAll("p,h1,h2,h3,h4,h5,h6")].filter(block=>block.textContent.trim()&&!block.contains(image));if(!blocks.length)return;
 alpChoice("Bild nach Absatz verschieben",blocks.map((block,index)=>[index,block.textContent.trim().slice(0,90)]),index=>{const target=blocks[index];if(target?.isConnected&&image.isConnected){target.after(e("p",{},image));i.dispatchEvent(new Event("input"))}})
}
let Ht={Start:''')
rep('alpButton("Tabelle in Text","≡",alpTableToText))','alpButton("Tabelle in Text","≡",alpTableToText),alpButton("Tabellenformatierung","▦",alpTableFormat))')
rep('alpButton("Bild formatieren","◩",()=>kt(r,s,()=>i.dispatchEvent(new Event(`input`)))))','alpButton("Bild formatieren","◩",()=>kt(r,s,()=>i.dispatchEvent(new Event(`input`)))),alpButton("Bild verschieben","↕",alpMoveImage))')
rep('alpButton("Datum und Uhrzeit","◷",alpDateTime))','alpButton("Datum und Uhrzeit","◷",alpDateTime),alpButton("Dokumentfeld einfügen","{ }",alpInsertProperty),alpButton("Dokumenteigenschaften","ⓘ",alpProperties))')
rep('alpButton("Umbrüche","↵",alpBreaks),','alpButton("Umbrüche","↵",alpBreaks),alpButton("Silbentrennung","A-",alpHyphenation),')
rep('printPreview:Gt,printFormat:','printPreview:Gt,properties:alpProperties,printFormat:')
rep('buttons[0],buttons[1],buttons[2],action(closeButton','buttons[0],buttons[1],buttons[2],action(t("Dokumenteigenschaften",d.properties),"ⓘ","Autor, Titel und weitere Felder"),action(closeButton')
rep('const margins=Mt(M.margins)?M.margins:{top:base,right:base,bottom:base,left:base};','const margins=Mt(M.margins)?{...M.margins}:{top:base,right:base,bottom:base,left:base};')
# DOCX export, native fields postprocess via JSZip (simple field and cached value), table styles and metadata, autoHyphenation.
dr('r.push(new Ws({children:n.length?n:[new Vo(``)]}))','''r.push(new Ws({children:n.length?n:[new Vo(``)],shading:f_(e.style.backgroundColor)?{fill:f_(e.style.backgroundColor)}:void 0,width:e.style.width.endsWith("cm")?{size:Math.round(parseFloat(e.style.width)*1440/2.54),type:"dxa"}:void 0,columnSpan:e.colSpan>1?e.colSpan:void 0,rowSpan:e.rowSpan>1?e.rowSpan:void 0,verticalAlign:{top:"top",middle:"center",bottom:"bottom"}[e.style.verticalAlign],borders:alpCellBorders(e)}))''')
dr('e.length&&n.push(new pc({rows:e}))','''e.length&&n.push(new pc({rows:e,columnWidths:[...a.rows[0].cells].every(cell=>cell.style.width.endsWith("cm"))?[...a.rows[0].cells].map(cell=>Math.round(parseFloat(cell.style.width)*1440/2.54)):void 0,layout:[...a.rows[0].cells].some(cell=>cell.style.width)?"fixed":void 0}))''')
dr('async function b_(e,t){','''function alpCellBorders(cell){const col=f_(cell.style.borderColor);if(!col||!cell.style.borderWidth)return;const width=parseFloat(cell.style.borderWidth);const edge={style:width===0?"nil":({solid:"single",dashed:"dashed",dotted:"dotted",double:"double"}[cell.style.borderStyle]||"single"),size:Math.max(2,Math.round(width*6)),color:col};return Object.fromEntries(["top","left","bottom","right"].map(side=>[side,edge]))}
async function b_(e,t){''')
# author field: docx simple field class discover later; cached run + field instr using raw components
dr('if(e.hasAttribute(`data-writer-tab`))return[new jn','''if(e.tagName==="SPAN"&&["author","title","subject","keywords"].includes(e.dataset.alpField))return alpFieldRuns(e.dataset.alpField,e.textContent,t);if(e.hasAttribute(`data-writer-tab`))return[new jn''')
dr('footers:e.footer||["left","center","right"].includes(e.alpPageNumber)?','footers:e.footer||e.alpFooterAuthor||["left","center","right"].includes(e.alpPageNumber)?')
dr('...(e.footer?[new Vo(e.footer)]:[]),','...(e.footer?[new Vo(e.footer)]:[]),...(e.alpFooterAuthor?[new Vo({children:alpFieldRuns("author",String(e.alpProperties?.author||""),{})})]:[]),')
dr('return Tp.toBlob(new Wf({background:','return Tp.toBlob(new Wf({creator:e[0]?.data?.alpProperties?.author||"",lastModifiedBy:e[0]?.data?.alpProperties?.author||"",title:e[0]?.data?.alpProperties?.title||"",subject:e[0]?.data?.alpProperties?.subject||"",keywords:e[0]?.data?.alpProperties?.keywords||"",description:e[0]?.data?.alpProperties?.description||"",hyphenation:{autoHyphenation:e[0]?.data?.alpHyphenation===true},background:')
# DOCX formatting preservation via XML mapping, only exact text matched; preserve actual runs for simple paragraphs, leave complex Mammoth structure intact.
dr('let d=l_(i,`sectPr`).at(-1),p={html:o.innerHTML};','''await alpRestoreFormatting(t,i,o.content);let d=l_(i,`sectPr`).at(-1),p={html:o.innerHTML};const core=t.file("docProps/core.xml");if(core){const props=c_(await core.async("string"));p.alpProperties=Object.fromEntries([["author","creator"],["title","title"],["subject","subject"],["keywords","keywords"],["description","description"]].map(([key,tag])=>[key,[...props.getElementsByTagNameNS("*",tag)][0]?.textContent?.slice(0,250)||""]))}const settings=t.file("word/settings.xml");if(settings){const hy=l_(c_(await settings.async("string")),"autoHyphenation")[0];p.alpHyphenation=!!hy&&!["0","false","off"].includes(hy.getAttributeNS(i_,"val"))}''')
dr('if(d){let e=l_(d,`pgSz`)[0],n=l_(d,`pgMar`)[0];','''if(d){let e=l_(d,`pgSz`)[0],n=l_(d,`pgMar`)[0];const sizes=[Number(e?.getAttributeNS(i_,"w")),Number(e?.getAttributeNS(i_,"h"))].sort((a,b)=>a-b);for(const [name,w,h] of [["A5",8391,11906],["Letter",12240,15840],["Legal",12240,20160]])if(Math.abs(sizes[0]-w)<50&&Math.abs(sizes[1]-h)<50)p.paperSize=name;''')
dr('function f_(e){','''function alpFieldRuns(key,value,style){
 const part=(type,text)=>{if(type!=="instr")return new jn({children:[ht(type)]});const a=new A("w:instrText");a.root.push(new Tt({space:"preserve"}),text);return new jn({children:[a]})};
 return [part("begin"),part("instr"," "+key.toUpperCase()+" "),part("separate"),new jn({...style,text:value}),part("end")];
}
async function alpRestoreFormatting(zip,xml,fragment){
 const child=(el,tag)=>[...el?.children||[]].find(n=>n.namespaceURI===i_&&n.localName===tag),attr=(el,name="val")=>el?.getAttributeNS(i_,name),val=(el,tag,name="val")=>attr(child(el,tag),name),number=x=>x!==null&&x!==undefined&&x!==""&&Number.isFinite(Number(x))?Number(x):null;
 const styleFile=zip.file("word/styles.xml"),styles=styleFile?c_(await styleFile.async("string")):null,styleMap=new Map((styles?l_(styles,"style"):[]).map(st=>[attr(st,"styleId"),st])),defaults=styles?l_(styles,"docDefaults")[0]:null;
 const applyRun=(el,pr)=>{if(!pr)return;let fam=val(pr,"rFonts","ascii")||val(pr,"rFonts","hAnsi"),sz=number(val(pr,"sz")),color=val(pr,"color"),fill=val(pr,"shd","fill");if(fam)el.style.fontFamily=fam;if(sz>0&&sz<=400)el.style.fontSize=sz/2+"pt";if(/^[0-9a-f]{6}$/i.test(color||""))el.style.color="#"+color;if(/^[0-9a-f]{6}$/i.test(fill||""))el.style.backgroundColor="#"+fill;for(const [tag,key,on,off] of [["b","fontWeight","bold","normal"],["i","fontStyle","italic","normal"],["u","textDecorationLine","underline","none"],["strike","textDecorationLine","line-through","none"]])if(child(pr,tag))el.style[key]=["0","false","off","none"].includes(val(pr,tag))?off:on;};
 const applyPara=(el,pr)=>{if(!pr)return;const align=val(pr,"jc");if(["left","center","right","both"].includes(align))el.style.textAlign=align==="both"?"justify":align;const sp=child(pr,"spacing"),ind=child(pr,"ind");for(const [a,prop] of [["before","marginTop"],["after","marginBottom"]]){const n=number(attr(sp,a));if(n!==null&&n>=0)el.style[prop]=n/20+"pt"}const line=number(attr(sp,"line"));if(line>0){const rule=attr(sp,"lineRule");if(rule==="exact"||rule==="atLeast"){el.dataset.writerLineRule=rule;el.dataset.writerLinePoints=line/20;el.style.lineHeight=line/20+"pt"}else el.style.lineHeight=String(line/240)}for(const [a,prop] of [["left","marginLeft"],["right","marginRight"],["firstLine","textIndent"],["hanging","textIndent"]]){const n=number(attr(ind,a));if(n!==null)el.style[prop]=n*2.54/1440*(a==="hanging"?-1:1)+"cm"}let fill=val(pr,"shd","fill");if(/^[0-9a-f]{6}$/i.test(fill||""))el.style.backgroundColor="#"+fill;};
 const chain=(id,seen=new Set())=>{const st=styleMap.get(id);if(!st||seen.has(id))return[];seen.add(id);return [...chain(val(st,"basedOn"),seen),st]};
 const norm=t=>t.replace(/\\s+/g," ").trim(),txt=p=>l_(p,"t").map(n=>n.textContent).join("");
 const paragraphs=new Map;for(const p of l_(xml,"p")){const key=norm(txt(p));if(!key)continue;if(!paragraphs.has(key))paragraphs.set(key,[]);paragraphs.get(key).push(p)}
 for(const el of fragment.querySelectorAll("p,h1,h2,h3,h4,h5,h6,li")){const source=paragraphs.get(norm(el.textContent))?.shift();if(!source)continue;const pr=child(source,"pPr"),styleId=val(pr,"pStyle")||"Normal";applyPara(el,child(child(defaults,"pPrDefault"),"pPr"));applyRun(el,child(child(defaults,"rPrDefault"),"rPr"));for(const style of chain(styleId)){applyPara(el,child(style,"pPr"));applyRun(el,child(style,"rPr"))}applyPara(el,pr);
 const runs=[...source.children].filter(n=>n.localName==="r"&&n.namespaceURI===i_);if(!el.querySelector("img,a,ul,ol,br")&&runs.length&&runs.every(run=>[...run.children].every(n=>["rPr","t"].includes(n.localName)))&&runs.map(txt).join("")===el.textContent){const newRuns=runs.map(run=>{const span=document.createElement("span"),rpr=child(run,"rPr");span.textContent=txt(run);for(const st of chain(val(rpr,"rStyle")))applyRun(span,child(st,"rPr"));applyRun(span,rpr);if(val(rpr,"vertAlign")==="superscript"||val(rpr,"vertAlign")==="subscript"){const sub=document.createElement(val(rpr,"vertAlign")==="superscript"?"sup":"sub");sub.append(span);return sub}return span});el.replaceChildren(...newRuns)}
 }
 const tables=l_(xml,"tbl"),htmlTables=[...fragment.querySelectorAll("table")];for(let idx=0;idx<Math.min(tables.length,htmlTables.length);idx++){const source=tables[idx],table=htmlTables[idx],rows=[...source.children].filter(n=>n.localName==="tr"),grid=l_(child(source,"tblGrid")||source,"gridCol").map(col=>Number(attr(col,"w")));if(rows.length!==table.rows.length)continue;for(let ri=0;ri<rows.length;ri++){const cells=[...rows[ri].children].filter(n=>n.localName==="tc");if(cells.length!==table.rows[ri].cells.length)continue;for(let ci=0;ci<cells.length;ci++){const cell=table.rows[ri].cells[ci],pr=child(cells[ci],"tcPr"),tw=Number(val(pr,"tcW","w"))||grid[ci],fill=val(pr,"shd","fill");if(tw>0&&(val(pr,"tcW","type")==="dxa"||!child(pr,"tcW")))cell.style.width=(tw*2.54/1440).toFixed(3)+"cm";if(/^[0-9a-f]{6}$/i.test(fill||""))cell.style.backgroundColor="#"+fill;const borders=child(pr,"tcBorders")||child(child(source,"tblPr"),"tblBorders"),top=child(borders,"top");if(top&&/^[0-9a-f]{6}$/i.test(attr(top,"color")||""))cell.style.border=(Number(attr(top,"sz"))/6||1)+"px solid #"+attr(top,"color");const al=val(pr,"vAlign");if(al)cell.style.verticalAlign=al==="center"?"middle":al;}}}
}
function f_(e){''')
# settings constructor uses hyphenation top-level? verify later.
s=s.replace('`0.1.30`','`0.1.31`').replace('"Version 0.1.30"','"Version 0.1.31"')
js.write_text(s);docx.write_text(d)
overlay='''
.paper td,.paper th {box-sizing:border-box;overflow-wrap:break-word}
.paper table {table-layout:fixed;max-width:100%}
.paper table:has(td[style*="width"],th[style*="width"]) {width:auto}
.paper [data-alp-field] {background:#dce7f54d;border-radius:2px}
@media print {.paper [data-alp-field]{background:transparent!important}}
@media screen {
.suite-writer .writer-toolbar[data-writer-tab="Einfügen"] [data-group="Tabellen"] .writer-group-controls {grid-template-columns:repeat(4,max-content)}
.suite-writer .writer-toolbar[data-writer-tab="Einfügen"] [data-group="Text"] .writer-group-controls {grid-template-columns:repeat(2,max-content)}
}
'''
css.write_text(css.read_text()+"\n"+overlay)
renames={p.name:p.name.replace("-0130.","-0131.") for p in (js,css,docx)}
for p in list(assets.glob("*.js"))+list(assets.glob("*.css"))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,docx):p.rename(p.with_name(renames[p.name]))
data= re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0131-"+hashlib.sha256((s+overlay).encode()).hexdigest()[:10]+m[2],sw.read_text());sw.write_text(data)
assert all((root/p).is_file() for p in json.loads(re.search(r"const files = (\[.*?\]);",data).group(1)))
