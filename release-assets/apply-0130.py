"""Writer milestone: native DOCX footnotes, page fields and bookmarks."""
from pathlib import Path
import hashlib,json,re,sys
root=Path(sys.argv[1]);assets=root/"assets";js,=assets.glob("index-*-0129.js");css,=assets.glob("index-*-0129.css");docx,=assets.glob("writer-docx-*.js")
html=root/"index.html";sw=root/"sw.js";s=js.read_text()
def rep(a,b):
 global s
 a=a.replace("§",chr(96));b=b.replace("§",chr(96))
 assert s.count(a)==1,a
 s=s.replace(a,b)
rep('const sel=V(),text=sel?.toString().trim();','const sel=V(),text=sel?alpSelectionText(sel).trim():"";')
rep('function alpTextToTable(){','''function alpSelectionText(range){
 const div=document.createElement("div");div.append(range.cloneContents());
 div.style.cssText="position:fixed;left:-100000px;top:0;width:500px;white-space:pre-wrap;pointer-events:none";
 document.body.append(div);const text=div.innerText;div.remove();return text;
}
function alpTextToTable(){''')
rep('a=/^#alpine-heading-\\d+$/.test(i||§§)','a=/^#(?:alpine-heading-\\d+|alpine-bookmark-[a-z0-9]{8,24})$/.test(i||§§)')
rep('c=s&&/^alpine-heading-\\d+$/.test(e.id)?e.id:§§','c=(s&&/^alpine-heading-\\d+$/.test(e.id)||e.tagName==="SPAN"&&/^alpine-bookmark-[a-z0-9]{8,24}$/.test(e.id))?e.id:§§')
rep('let t=e.tagName===§IMG§?e.getAttribute(§src§):null','''if(e.hasAttribute("data-alp-note-list")){e.remove();continue}let foot=e.tagName==="SUP"&&/^[a-z0-9]{8,24}$/.test(e.dataset.alpFootnote||"")?e.dataset.alpFootnote:"",bookmark=e.tagName==="SPAN"&&/^alpine-bookmark-[a-z0-9]{8,24}$/.test(e.id)?(e.dataset.alpBookmark||"").slice(0,100):"";
let t=e.tagName===§IMG§?e.getAttribute(§src§):null''')
rep('c&&(e.id=c),s>6','c&&(e.id=c),bookmark&&(e.dataset.alpBookmark=bookmark),foot&&(e.dataset.alpFootnote=foot,e.setAttribute("contenteditable","false")),s>6')
rep('function Ee(){de(i,!!M.numberedHeadings),St(i);','function Ee(){de(i,!!M.numberedHeadings),St(i);alpRenderNotes(i);')
rep('let t=e.target.closest(§[data-alpine-toc] a§);','let t=e.target.closest(§a[href^="#alpine-"]§);')
rep('/^#alpine-heading-\\d+$/.test(t.getAttribute(§href§))','/^#(?:alpine-heading-\\d+|alpine-bookmark-[a-z0-9]{8,24})$/.test(t.getAttribute(§href§))')
rep('§alpComments§];function Be()','§alpComments§,§alpFootnotes§,§alpWatermark§,§alpPageNumber§];function Be()')
rep('paper.style.page="writer-custom";','paper.style.page="writer-custom";if(typeof data.alpWatermark==="string"&&data.alpWatermark.trim())paper.dataset.alpWatermark=data.alpWatermark.slice(0,80);else delete paper.dataset.alpWatermark;')
rep('A.textContent="@page { size: "+w+"cm "+h+"cm; margin:0; } @page writer-custom { size: "+w+"cm "+h+"cm; margin:0; }"','''let number=["left","center","right"].includes(e.alpPageNumber)?e.alpPageNumber:null;let boxes=number?["left","center","right"].map(side=>"@bottom-"+side+" { content: "+(side===number?"counter(page)":"none")+"; font: 9pt Arial; }").join(" "):"";let pageRules="size: "+w+"cm "+h+"cm; margin:0; "+(number?"margin-bottom:8mm; ":"")+boxes;A.textContent="@page { "+pageRules+" } @page writer-custom { "+pageRules+" }"''')
rep('const sheet=e("section",{class:"alp-print-root","aria-hidden":"true",style:"--print-left:"+margins.left+"cm;--print-right:"+margins.right+"cm"},','''if(["left","center","right"].includes(M.alpPageNumber))margins.bottom=Math.max(0,margins.bottom-.8);
  const sheet=e("section",{class:"alp-print-root","aria-hidden":"true",style:"--print-left:"+margins.left+"cm;--print-right:"+margins.right+"cm"},''')
rep('if(M.designPageColor)sheet.style.backgroundColor=copy.style.backgroundColor;','if(M.designPageColor)sheet.style.backgroundColor=copy.style.backgroundColor;if(M.alpWatermark)sheet.dataset.alpWatermark=String(M.alpWatermark).slice(0,80);')
rep('t.innerHTML=G(i.innerHTML),ut(t,M.defaultFont)','t.innerHTML=G(i.innerHTML),alpRenderNotes(t),ut(t,M.defaultFont)')
rep('let Ht={Start:', '''function alpId(){return Math.random().toString(36).slice(2,12)+Date.now().toString(36).slice(-5)}
function alpRenderNotes(target){
 const refs=[...target.querySelectorAll("sup[data-alp-footnote]")];let list=target.querySelector("[data-alp-note-list]");
 const notes=M.alpFootnotes&&typeof M.alpFootnotes==="object"?M.alpFootnotes:{};
 if(!refs.length){list?.remove();return}
 if(!list){list=e("div",{"data-alp-note-list":"","contenteditable":"false",class:"alp-note-list"});target.append(list)}
 const labels=new Map;for(const ref of refs){const id=ref.dataset.alpFootnote;if(!labels.has(id))labels.set(id,labels.size+1);if(ref.textContent!==String(labels.get(id)))ref.textContent=String(labels.get(id))}
 const entries=[...labels].map(([id,num])=>e("p",{},e("sup",{},String(num)), " "+String(notes[id]||"")));
 const content=e("div",{},e("strong",{},"Fußnoten"),...entries).innerHTML;if(list.innerHTML!==content)list.innerHTML=content;
}
async function alpFootnote(){
 const selected=V(),text=await r.ask("Fußnote einfügen","");if(!text?.trim())return;
 const id=alpId();M.alpFootnotes=M.alpFootnotes&&typeof M.alpFootnotes==="object"?M.alpFootnotes:{};M.alpFootnotes[id]=text.trim().slice(0,4000);
 const range=selected?.cloneRange();range?.collapse(false);p("insertHTML",e("sup",{"data-alp-footnote":id,contenteditable:"false"},"1").outerHTML,range);r.change();
}
function alpManageFootnotes(){
 const refs=[...new Set([...i.querySelectorAll("sup[data-alp-footnote]")].map(node=>node.dataset.alpFootnote))];
 r.show("Fußnoten verwalten",e("div",{class:"alp-feature-list"},...refs.map((id,index)=>e("div",{class:"alp-feature-row"},e("div",{},e("strong",{},"Fußnote "+(index+1)),e("p",{},M.alpFootnotes?.[id]||"")),e("button",{type:"button",onclick:async()=>{const text=await r.ask("Fußnote bearbeiten",M.alpFootnotes?.[id]||"");if(text?.trim()){M.alpFootnotes[id]=text.trim().slice(0,4000);i.dispatchEvent(new Event("input"));alpManageFootnotes()}}},"Bearbeiten"),e("button",{type:"button",onclick:()=>{i.querySelectorAll('sup[data-alp-footnote="'+id+'"]').forEach(node=>node.remove());i.dispatchEvent(new Event("input"));alpManageFootnotes()}},"Entfernen"))),refs.length?null:e("p",{},"Keine Fußnoten.")));
}
async function alpBookmark(){
 const sel=V();if(!sel||sel.collapsed){r.notice("Markiere zuerst den Text für die Textmarke.");return}
 const name=await r.ask("Name der Textmarke",sel.toString().slice(0,60));if(!name?.trim())return;
 const span=e("span",{id:"alpine-bookmark-"+alpId(),"data-alp-bookmark":name.trim().slice(0,100)});span.append(sel.cloneContents());p("insertHTML",span.outerHTML,sel);
}
function alpCrossReference(){
 const marks=[...i.querySelectorAll("span[data-alp-bookmark]")];if(!marks.length){r.notice("Erstelle zuerst eine Textmarke.");return}
 const target=V();alpChoice("Querverweis",marks.map(mark=>[mark.id,mark.dataset.alpBookmark]),id=>{const mark=marks.find(mark=>mark.id===id);p("insertHTML",e("a",{href:"#"+id},mark.dataset.alpBookmark).outerHTML,target)});
}
function alpBookmarks(){
 const marks=[...i.querySelectorAll("span[data-alp-bookmark]")];r.show("Textmarken",e("div",{class:"alp-feature-list"},...marks.map(mark=>e("div",{class:"alp-feature-row"},e("div",{},e("strong",{},mark.dataset.alpBookmark),e("p",{},mark.textContent.slice(0,100))),e("button",{type:"button",onclick:()=>{r.close();mark.scrollIntoView({block:"center"});i.focus({preventScroll:true});const range=document.createRange();range.selectNodeContents(mark);const selection=getSelection();selection.removeAllRanges();selection.addRange(range)}},"Gehe zu"),e("button",{type:"button",onclick:()=>{mark.replaceWith(...mark.childNodes);i.dispatchEvent(new Event("input"));alpBookmarks()}},"Entfernen"))),marks.length?null:e("p",{},"Keine Textmarken.")));
}
function alpPageNumber(){alpChoice("Seitenzahlen",[["left","Unten links"],["center","Unten mittig"],["right","Unten rechts"],["","Keine Seitenzahlen"]],value=>{M.alpPageNumber=value;j();r.change();r.notice(value?"Seitenzahlen für DOCX und kompatible Druckvorschau aktiviert.":"Seitenzahlen entfernt.")})}
async function alpWatermark(){
 const text=await r.ask("Wasserzeichen (Bildschirm und Druck)",M.alpWatermark||"ENTWURF");if(text==null)return;M.alpWatermark=text.trim().slice(0,80);j();r.change();
}
function alpRemoveWatermark(){delete M.alpWatermark;j();r.change()}
function alpCover(){
 const title=e("input",{value:r.name||"",required:true,maxlength:150,"aria-label":"Titel"}),subtitle=e("input",{maxlength:200,"aria-label":"Untertitel"}),author=e("input",{maxlength:100,"aria-label":"Autor"});r.show("Deckblatt einfügen",e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();const page=e("div",{},e("p",{style:"text-align:center;margin-top:3cm;color:#245687;font-size:30pt"},title.value),e("p",{style:"text-align:center;font-size:18pt"},subtitle.value),e("p",{style:"text-align:center;margin-top:2cm;font-size:12pt"},author.value),e("p",{style:"text-align:center"},new Date().toLocaleDateString("de-AT")));const range=document.createRange();range.selectNodeContents(i);range.collapse(true);r.close();p("insertHTML",page.outerHTML+'<hr data-page-break><p><br></p>',range)}},e("label",{},"Titel",title),e("label",{},"Untertitel",subtitle),e("label",{},"Autor",author),e("button",{type:"submit",class:"primary"},"Einfügen")))
}
function alpEquation(){
 const sel=V();const formula=e("input",{type:"text",required:true,maxlength:300,"aria-label":"Formel",value:sel?.toString()||""});r.show("Einfache Formel (Text)",e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();r.close();p("insertText",formula.value,sel)}},e("label",{},"Formel",formula),e("div",{class:"alp-equation-symbols"},...["＋","−","×","÷","√","∑","∫","π","∞","≈","≤","≥","²","³","α","β","Δ"].map(symbol=>e("button",{type:"button",onclick:()=>{const start=formula.selectionStart??formula.value.length;formula.setRangeText(symbol,start,formula.selectionEnd??start,"end");formula.focus()}},symbol))),e("small",{},"Einfügen als bearbeitbarer Text; kein vollständiger mathematischer Formeleditor."),e("button",{type:"submit",class:"primary"},"Einfügen")));
}
let Ht={Start:''')
rep('C(§Seiten§,alpButton("Leere Seite"','C(§Seiten§,alpButton("Deckblatt","▤",alpCover),alpButton("Leere Seite"')
rep('C(§Links§,alpButton("Link einfügen","↗",ne,"alp-large"))','C(§Links§,alpButton("Link einfügen","↗",ne),alpButton("Textmarke einfügen","⚑",alpBookmark),alpButton("Textmarken verwalten","☷",alpBookmarks))')
rep('C(§Kopf- und Fußzeile§,alpButton("Kopf- und Fußzeile","☷",ae,"alp-large"))','C(§Kopf- und Fußzeile§,alpButton("Kopf- und Fußzeile","☷",ae),alpButton("Seitenzahlen","#",alpPageNumber))')
rep('C(§Symbole§,alpButton("Symbol","Ω",alpSymbolChooser,"alp-large")','C(§Symbole§,alpButton("Einfache Formel","∑",alpEquation),alpButton("Symbol","Ω",alpSymbolChooser)')
rep('alpButton("Seitenrahmen","□",()=>alpPageChooser(true)))','alpButton("Seitenrahmen","□",()=>alpPageChooser(true)),alpButton("Wasserzeichen","▧",alpWatermark),alpButton("Wasserzeichen entfernen","×",alpRemoveWatermark))')
rep('C(§Endnoten§,alpButton("Endnote einfügen","¹",alpEndnote,"alp-large"))','C(§Fuß- und Endnoten§,alpButton("Fußnote einfügen","¹",alpFootnote),alpButton("Fußnoten verwalten","☷",alpManageFootnotes),alpButton("Endnote einfügen","²",alpEndnote))')
rep('C(§Beschriftungen§,alpButton("Beschriftung einfügen","▧",alpCaption,"alp-large"))','C(§Beschriftungen§,alpButton("Beschriftung einfügen","▧",alpCaption),alpButton("Querverweis","↗",alpCrossReference))')
s=s.replace(chr(96)+'0.1.29'+chr(96),chr(96)+'0.1.30'+chr(96)).replace('"Version 0.1.29"','"Version 0.1.30"')
js.write_text(s)
d=docx.read_text()
def dr(a,b):
 global d
 a=a.replace("§",chr(96));b=b.replace("§",chr(96))
 assert d.count(a)==1,a
 d=d.replace(a,b)
dr('if(e.hasAttribute(§data-writer-tab§))return[new jn','''if(e.tagName==="SUP"&&/^\\d+$/.test(e.dataset.alpFootnote||"")){let ref=new A("w:footnoteReference");ref.root.push(new Qc({id:Number(e.dataset.alpFootnote)}));return[new jn({style:"FootnoteReference",children:[ref]})]}if(e.hasAttribute(§data-writer-tab§))return[new jn''')
dr('return e.tagName===§A§&&e.getAttribute(§href§)&&!e.getAttribute(§href§).startsWith(§#§)?[new xo({link:e.getAttribute(§href§),children:n})]:n','''if(e.tagName==="SPAN"&&/^alpine-bookmark-[a-z0-9]{8,24}$/.test(e.id))return[new ho({id:e.id.replace("alpine-bookmark-","AlpineBookmark_"),children:n})];if(e.tagName==="A"&&/^#alpine-bookmark-[a-z0-9]{8,24}$/.test(e.getAttribute("href")||""))return[new yo(n,cn(),e.getAttribute("href").slice(1).replace("alpine-bookmark-","AlpineBookmark_"))];return e.tagName===§A§&&e.getAttribute(§href§)&&!e.getAttribute(§href§).startsWith(§#§)?[new xo({link:e.getAttribute(§href§),children:n})]:n''')
dr('async function x_({data:e,html:t},n){let r=document.createElement(§template§);r.innerHTML=t;','''async function x_({data:e,html:t},n,notes){let r=document.createElement(§template§);r.innerHTML=t;let used=new Map;for(const note of r.content.querySelectorAll("sup[data-alp-footnote]")){const key=note.dataset.alpFootnote;let id=used.get(key);if(!id){id=Object.keys(notes).length+1;used.set(key,id);notes[id]={children:[new Vo(String(e.alpFootnotes?.[key]||""))]}}note.dataset.alpFootnote=String(id)}''')
dr('footers:e.footer?{default:new Kf(l(e.footer))}:void 0','''footers:e.footer||["left","center","right"].includes(e.alpPageNumber)?{default:new Kf({children:[...(e.footer?[new Vo(e.footer)]:[]),...(["left","center","right"].includes(e.alpPageNumber)?[new Vo({alignment:e.alpPageNumber,children:[new jn({children:[On.CURRENT]})]})]:[])]})}:void 0''')
dr('async function S_(e){let t=[],n=[];for(let r of e)t.push(await x_(r,n));','async function S_(e){let t=[],n=[],notes={};for(let r of e)t.push(await x_(r,n,notes));')
dr('numbering:{config:n},sections:t}))','numbering:{config:n},footnotes:notes,sections:t}))')
docx.write_text(d)
overlay="""
.alp-note-list,[data-alp-note-list] {border-top:1px solid #aebdca;margin-top:24px;padding-top:8px;font-size:10pt;color:inherit}
.alp-note-list p,[data-alp-note-list] p {margin:3px 0}
.paper sup[data-alp-footnote] {color:#185b98;cursor:default}
.paper span[data-alp-bookmark] {border-bottom:1px dotted #6988af}
.alp-equation-symbols {display:flex;gap:4px;flex-wrap:wrap}
.alp-equation-symbols button {min-width:36px}
@media screen {
 .paper[data-alp-watermark] {position:relative}
 .paper[data-alp-watermark]::after {content:attr(data-alp-watermark);position:absolute;inset:40% 3% auto;text-align:center;transform:rotate(-30deg);font:700 clamp(26px,5vw,64px) Arial;color:#46627d26;overflow-wrap:anywhere;pointer-events:none}
 .suite-writer .writer-toolbar[data-writer-tab="Einfügen"] [data-group="Seiten"] .writer-group-controls {grid-template-columns:repeat(2,max-content)}
 .suite-writer .writer-toolbar[data-writer-tab="Einfügen"] [data-group="Symbole"] .writer-group-controls {grid-template-columns:repeat(2,max-content)}
 .suite-writer .writer-toolbar[data-writer-tab="Entwurf"] [data-group="Seitenhintergrund"] .writer-group-controls {grid-template-columns:repeat(2,max-content)}
}
@media print {
 .alp-print-root[data-alp-watermark]::before {content:attr(data-alp-watermark);position:fixed;inset:40% 4% auto;transform:rotate(-30deg);text-align:center;font:700 45pt Arial;color:#46627d26;overflow-wrap:anywhere;pointer-events:none}
 .paper span[data-alp-bookmark] {border:0}
}
"""
css.write_text(css.read_text()+"\n"+overlay)
renames={p.name:p.name.replace("-0129.","-0130.") for p in (js,css)}
renames[docx.name]=docx.stem+"-0130"+docx.suffix
for p in list(assets.glob("*.js"))+list(assets.glob("*.css"))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,docx):p.rename(p.with_name(renames[p.name]))
data,count=re.subn(r"(const cacheName = prefix + ')[^']+(')",lambda m:m[1]+"writer-features-0130-"+hashlib.sha256((s+overlay).encode()).hexdigest()[:10]+m[2],sw.read_text())
# literal plus in cache declaration
if count!=1:
 data,count=re.subn(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0130-"+hashlib.sha256((s+overlay).encode()).hexdigest()[:10]+m[2],sw.read_text())
assert count==1;sw.write_text(data)
assert all((root/p).is_file() for p in json.loads(re.search(r"const files = (\[.*?\]);",data).group(1)))
print("AlpineOffice 0.1.30: native DOCX notes, bookmarks, page fields and authoring tools.")
