"""Clean native Writer printing and a distinct, responsive File workspace."""
from pathlib import Path
import hashlib,json,re,sys
root=Path(sys.argv[1]); assets=root/"assets"; js,=assets.glob("index-*-0127.js");css,=assets.glob("index-*-0127.css")
html=root/"index.html";sw=root/"sw.js"
s=js.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
rep('A.textContent="@page writer-custom { size: "+w+"cm "+h+"cm; margin: "+At.map(t=>(Mt(e.margins)?e.margins[t]:base)+"cm").join(" ")+"; }"','A.textContent="@page { size: "+w+"cm "+h+"cm; margin:0; } @page writer-custom { size: "+w+"cm "+h+"cm; margin:0; }"')
rep('function Gt(){let t=e(`article`,{class:`paper print-preview-paper`', '''function alpPreparePrint(){
  document.querySelectorAll(".alp-print-root").forEach(node=>node.remove());
  const base={normal:1.4,narrow:.8,wide:2.4}[M.margin]||1.4;
  const margins=Mt(M.margins)?M.margins:{top:base,right:base,bottom:base,left:base};
  const copy=i.cloneNode(true);
  copy.removeAttribute("contenteditable");copy.removeAttribute("role");copy.removeAttribute("data-placeholder");copy.removeAttribute("aria-label");copy.removeAttribute("data-alp-grid");copy.removeAttribute("data-marks");
  copy.classList.add("alp-print-content");
  const band=(tag,side,text)=>e(tag,{},e("tr",{},e("td",{class:"alp-print-"+side,style:"height:"+margins[side]+"cm"},text?e("div",{class:"alp-print-band"},text):null)));
  const sheet=e("section",{class:"alp-print-root","aria-hidden":"true",style:"--print-left:"+margins.left+"cm;--print-right:"+margins.right+"cm"},
    e("table",{class:"alp-print-table"},band("thead","top",M.header),e("tbody",{},e("tr",{},e("td",{},copy))),band("tfoot","bottom",M.footer)));
  if(M.designPageColor)sheet.style.backgroundColor=copy.style.backgroundColor;
  document.body.append(sheet);
}
function Gt(){let t=e(`article`,{class:`paper print-preview-paper`''')
rep('body:Ce,output:Ut,status:o,printPreview:Gt','body:Ce,output:Ut,status:o,beforePrint:alpPreparePrint,printPreview:Gt')
rep('function g(){d.printPreview?Ln','function g(){if(n.kind==="writer"){K.close();p();return}d.printPreview?Ln')
rep('window.addEventListener(`beforeprint`,()=>In?.()),window.addEventListener(`beforeunload`','window.addEventListener(`beforeprint`,()=>In?.()),window.addEventListener("afterprint",()=>document.querySelectorAll(".alp-print-root").forEach(node=>node.remove())),window.addEventListener(`beforeunload`')
rep('function A(e){s=e;let n=e===`Datei`?f:C[e];o.classList.toggle(`writer-toolbar`,y),y&&(o.dataset.writerTab=e),o.replaceChildren(...y?b(n):n),','''function alpFilePage(){
 const action=(button,icon,detail)=>{button.classList.add("alp-file-action");const label=button.textContent;button.replaceChildren(e("span",{class:"alp-file-icon","aria-hidden":"true"},icon),e("span",{class:"alp-file-text"},e("strong",{},label),detail?e("small",{},detail):null));return button};
 const card=(title,...items)=>e("section",{class:"alp-file-card"},e("h3",{},h(title)),...items);
 const newButton=t(h("Neues Dokument"),$(()=>Q("writer"))),openButton=t(h("Öffnen"),Zn),closeButton=t(h("Dokument schließen"),()=>qn(n.id));
 const buttons=f.map((button,index)=>action(button,["↓","⇩","✎","W","T","‹›","▤"][index]||"↓",["Änderungen in einer AlpineOffice-Datei sichern","Eine neue Dateikopie speichern","Dokumenttitel ändern","Als bearbeitbares Word-Dokument","Text ohne Formatierung","Als HTML-Datei","Druckdialog oder PDF öffnen"][index]||""));
 return e("div",{class:"alp-file-page"},
   e("div",{class:"alp-file-heading"},t(h("Zurück zum Dokument"),()=>A("Start"),{class:"alp-file-back"}),e("h2",{},h("Datei"))),
   e("div",{class:"alp-file-grid"},
     e("div",{class:"alp-file-left"},
       card("Datei",action(newButton,"＋","Leeres Textdokument erstellen"),action(openButton,"↗","Datei von diesem Gerät öffnen"),buttons[0],buttons[1],buttons[2],action(closeButton,"×","Dokument schließen")),
       card("Exportieren",...buttons.slice(3,-1),buttons[buttons.length-1])),
     e("aside",{class:"alp-file-info"},zn("writer"),e("h2",{},n.title),e("p",{},h("AlpineWriter-Dokument")),e("dl",{},e("dt",{},h("Papierformat")),e("dd",{},d.printFormat()),e("dt",{},h("Speicherort")),e("dd",{},h("Lokal auf diesem Gerät"))))));
}
function A(e){s=e;let n=e===`Datei`?f:C[e];o.classList.toggle(`writer-toolbar`,y),y&&(o.dataset.writerTab=e),o.replaceChildren(...(y&&e==="Datei"?[alpFilePage()]:y?b(n):n)),''')
# The shared button nodes are reused; preserve text when reopening File.
rep('const label=button.textContent;button.replaceChildren','const label=button.dataset.alpFileLabel||button.textContent;button.dataset.alpFileLabel=label;button.replaceChildren')
# file fullscreen when expanded, avoid overlaying native print
s=s.replace('`0.1.27`','`0.1.28`').replace('"Version 0.1.27"','"Version 0.1.28"')
js.write_text(s)
overlay="""
.alp-print-root {display:none}
@media print {
 html:has(.alp-print-root),body:has(.alp-print-root) {margin:0!important;padding:0!important;min-height:0!important;height:auto!important;overflow:visible!important;background:#fff!important}
 body:has(.alp-print-root)>:not(.alp-print-root) {display:none!important}
 .alp-print-root {display:block!important;box-sizing:border-box;width:100%;margin:0;padding:0 var(--print-right) 0 var(--print-left);color:#000;page:auto!important;print-color-adjust:exact}
 .alp-print-table {width:100%;border:0;border-collapse:collapse;table-layout:fixed;margin:0;padding:0;page:auto!important}
 .alp-print-table>thead {display:table-header-group}
 .alp-print-table>tfoot {display:table-footer-group}
 .alp-print-table> :is(thead,tbody,tfoot)>tr>td {padding:0;border:0;vertical-align:top}
 .alp-print-table>thead>tr>td {vertical-align:bottom;padding-bottom:2mm}
 .alp-print-table>tfoot>tr>td {padding-top:2mm}
 .alp-print-band {font:9pt Arial,sans-serif;color:#33475b;white-space:pre-wrap;overflow-wrap:anywhere}
 .alp-print-root .alp-print-content {page:auto!important;width:100%!important;max-width:none!important;min-height:0!important;height:auto!important;aspect-ratio:auto!important;margin:0!important;padding:0!important;box-shadow:none!important;border:0;zoom:1!important;outline:0!important;overflow:visible!important;display:block}
 .alp-print-content:empty::before {content:none!important}
 .alp-print-content [data-page-break] {break-after:page;border:0;margin:0}
}
@media screen {
 .suite-writer .writer-toolbar[data-writer-tab="Datei"]:not([hidden]) {display:block;min-height:0;padding:0;overflow:visible;background:var(--stage);flex:1}
 .suite-writer .workspace:has(.writer-toolbar[data-writer-tab="Datei"]:not([hidden])) > :is(.work-body,.statusbar) {display:none}
 .suite-writer .writer-toolbar[data-writer-tab="Datei"] > .writer-ribbon-display {display:none}
 .alp-file-page {max-width:1130px;margin:0 auto;padding:clamp(16px,3vw,34px);color:var(--text)}
 .alp-file-heading {display:flex;align-items:center;gap:18px;margin:0 0 20px}
 .alp-file-heading h2 {margin:0;font-size:26px;font-weight:650}
 .alp-file-back {background:var(--surface);border:1px solid var(--line);border-radius:8px;min-height:40px;padding:8px 14px;color:var(--module);text-align:left}
 .alp-file-grid {display:grid;grid-template-columns:minmax(0,1.65fr) minmax(210px,1fr);align-items:start;gap:20px}
 .alp-file-left {display:grid;gap:14px}
 .alp-file-card,.alp-file-info {background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:16px;box-shadow:0 3px 12px #12385b0a}
 .alp-file-card h3 {margin:0 0 10px;font-size:15px;color:var(--muted);font-weight:600}
 .alp-file-card {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px}
 .alp-file-card h3 {grid-column:1/-1}
 .alp-file-action {display:flex!important;align-items:center;justify-content:flex-start;gap:10px;min-width:0;min-height:58px;background:var(--surface);border:1px solid var(--line);border-radius:9px;padding:8px;text-align:left;white-space:normal}
 .alp-file-action:hover,.alp-file-action:focus-visible {border-color:var(--module);background:color-mix(in srgb,var(--surface) 91%,var(--module))}
 .alp-file-icon {display:grid;place-items:center;flex:0 0 32px;width:32px;height:32px;border-radius:7px;background:color-mix(in srgb,var(--surface) 86%,var(--module));color:var(--module);font-weight:700;font-size:18px}
 .alp-file-text {display:grid;gap:3px;min-width:0;line-height:1.2}
 .alp-file-text strong {font-size:13px;font-weight:600;overflow-wrap:anywhere}
 .alp-file-text small {font-size:11px;color:var(--muted);overflow-wrap:anywhere}
 .alp-file-info {padding:24px;min-width:0}
 .alp-file-info img {width:48px;height:48px;object-fit:contain}
 .alp-file-info h2 {font-size:21px;overflow-wrap:anywhere;margin:12px 0 4px}
 .alp-file-info p {color:var(--muted);margin:0 0 20px}
 .alp-file-info dl {border-top:1px solid var(--line);padding-top:14px;margin:0;display:grid;gap:6px}
 .alp-file-info dt {color:var(--muted);font-size:12px}.alp-file-info dd {margin:0 0 8px;font-size:14px}
 @media(max-width:850px) {.alp-file-grid {grid-template-columns:1fr}.alp-file-info {grid-row:1;padding:16px}.alp-file-info img {float:left;margin-right:12px}.alp-file-info dl {display:grid;grid-template-columns:auto 1fr;gap:6px 12px}}
 @media(max-width:480px) {.alp-file-card {grid-template-columns:1fr}.alp-file-heading {gap:10px}.alp-file-heading h2 {font-size:22px}}
}
"""
css.write_text(css.read_text()+"\n"+overlay)
renames={p.name:p.name.replace("-0127.","-0128.") for p in (js,css)}
for p in list(assets.glob("*.js"))+list(assets.glob("*.css"))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
data,count=re.subn(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-print-0128-"+hashlib.sha256((s+overlay).encode()).hexdigest()[:10]+m[2],sw.read_text())
assert count==1;sw.write_text(data)
assert all((root/p).is_file() for p in json.loads(re.search(r"const files = (\[.*?\]);",data).group(1)))
print("AlpineOffice 0.1.28: direct clean printing and File workspace.")
