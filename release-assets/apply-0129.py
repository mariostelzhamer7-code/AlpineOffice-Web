"""Writer feature parity increment: optional rulers, accessibility, speech, tables, history."""
from pathlib import Path
import hashlib,json,re,sys
root=Path(sys.argv[1]);assets=root/"assets";js,=assets.glob("index-*-0128.js");css,=assets.glob("index-*-0128.css")
html=root/"index.html";sw=root/"sw.js";s=js.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
rep('P.hidden=M.showRuler===false;','P.hidden=M.showRuler!==true;')
# Ensure old print fragment cannot survive a navigation after a cancelled print.
rep('function yr(){Fn++,','function yr(){document.querySelectorAll(".alp-print-root").forEach(node=>node.remove());Fn++,')
rep('let Ht={Start:', '''function alpDateTime(){
 const now=new Date(),lang=M.proofLanguage||i.lang||"de-AT";
 const options=[now.toLocaleDateString(lang),now.toLocaleDateString(lang,{day:"numeric",month:"long",year:"numeric"}),now.toLocaleString(lang,{dateStyle:"short",timeStyle:"short"}),now.toLocaleTimeString(lang,{hour:"2-digit",minute:"2-digit"})];
 const selection=V();alpChoice("Datum und Uhrzeit",options.map(value=>[value,value]),value=>p("insertText",value,selection));
}
function alpSelectedTable(){
 const range=V();const node=range?.startContainer;const table=(node?.nodeType===1?node:node?.parentElement)?.closest("table");
 if(!table||!i.contains(table)){r.notice(h("Wähle zuerst eine Tabellenzelle aus."));return null}return table;
}
function alpTableRows(table){return [...table.rows]}
function alpTableHeader(){
 const table=alpSelectedTable();if(!table)return;
 const row=table.rows[0];if(!row)return;
 const toHeader=[...row.cells].some(cell=>cell.tagName!=="TH");
 for(const cell of [...row.cells]){const next=document.createElement(toHeader?"th":"td");for(const attr of [...cell.attributes])next.setAttribute(attr.name,attr.value);next.append(...cell.childNodes);cell.replaceWith(next)}
 i.dispatchEvent(new Event("input"));r.notice(h(toHeader?"Kopfzeile eingerichtet.":"Kopfzeile entfernt."));
}
function alpSortTable(){
 const table=alpSelectedTable();if(!table)return;
 const rows=alpTableRows(table);
 if(rows.length<2||rows.some(row=>[...row.cells].some(cell=>cell.rowSpan!==1||cell.colSpan!==1))||rows.some(row=>row.cells.length!==rows[0].cells.length)){r.notice(h("Sortieren ist für gleichmäßige Tabellen ohne verbundene Zellen verfügbar."));return}
 const col=e("select",{"aria-label":"Spalte"},Array.from({length:rows[0].cells.length},(_,n)=>e("option",{value:n},h("Spalte")+" "+(n+1))));
 const order=e("select",{"aria-label":"Reihenfolge"},e("option",{value:"asc"},"A–Z / 1–9"),e("option",{value:"desc"},"Z–A / 9–1"));
 const header=e("input",{type:"checkbox",checked:[...rows[0].cells].every(cell=>cell.tagName==="TH")});
 r.show(h("Tabelle sortieren"),e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();if(!table.isConnected)return;const start=header.checked?1:0;const key=Number(col.value);const sorted=rows.slice(start).sort((a,b)=>a.cells[key].textContent.localeCompare(b.cells[key].textContent,M.proofLanguage||"de-AT",{numeric:true,sensitivity:"base"})*(order.value==="asc"?1:-1));if(!sorted.length){r.close();return}const parent=rows[start].parentElement;if(sorted.some(row=>row.parentElement!==parent)){r.notice("Tabellenbereiche müssen getrennt sortiert werden.");return}for(const row of sorted)parent.append(row);i.dispatchEvent(new Event("input"));r.close()}},e("label",{},h("Spalte"),col),e("label",{},h("Reihenfolge"),order),e("label",{class:"alp-check-row"},header,h("Erste Zeile als Kopfzeile behalten")),e("button",{type:"submit",class:"primary"},h("Sortieren"))));
}
function alpTextToTable(){
 const sel=V(),text=sel?.toString().trim();if(!text){r.notice(h("Markiere zuerst Text mit Zeilen und Trennzeichen."));return}
 const sep=e("select",{"aria-label":"Trennzeichen"},e("option",{value:"tab"},"Tabulator"),e("option",{value:"semicolon"},"Semikolon"),e("option",{value:"comma"},"Komma"));
 r.show(h("Text in Tabelle umwandeln"),e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();const delimiter={tab:"\\t",semicolon:";",comma:","}[sep.value];const rows=text.split(/\\r?\\n/).map(line=>line.split(delimiter));const cols=Math.max(...rows.map(row=>row.length));if(rows.length>100||cols>20){r.notice("Maximal 100 Zeilen und 20 Spalten.");return}const table=e("table",{},e("tbody",{},rows.map(row=>e("tr",{},Array.from({length:cols},(_,n)=>e("td",{},row[n]||e("br")))))));r.close();p("insertHTML",table.outerHTML+"<p><br></p>",sel)}},e("label",{},h("Trennzeichen"),sep),e("button",{type:"submit",class:"primary"},h("Umwandeln"))));
}
function alpTableToText(){
 const table=alpSelectedTable();if(!table)return;const sel=document.createRange();sel.selectNode(table);
 alpChoice("Tabelle in Text umwandeln",[["tab","Tabulator"],["semicolon","Semikolon"],["comma","Komma"]],value=>{const sep={tab:"\\t",semicolon:"; ",comma:", "}[value];const paragraphs=alpTableRows(table).map(row=>e("p",{},[...row.cells].map(cell=>cell.innerText??cell.textContent).join(sep)).outerHTML).join("");p("insertHTML",paragraphs,sel)});
}
function alpAccessibility(){
 const issues=[];let last=0;
 for(const node of i.querySelectorAll("h1,h2,h3,h4,h5,h6")){
  const level=Number(node.tagName.slice(1));if(level>last+1)issues.push({label:"Überschriftenebene übersprungen",detail:node.textContent.trim().slice(0,100),node});last=level;
 }
 for(const node of i.querySelectorAll("img")){
  const alt=node.getAttribute("alt")||"";if(!alt.trim()||/\\.(png|jpe?g|gif|webp)$/i.test(alt.trim()))issues.push({label:"Bildbeschreibung fehlt oder ist nur ein Dateiname",detail:alt||"Bild",node,image:true});
 }
 for(const node of i.querySelectorAll("table"))if(!node.querySelector("th"))issues.push({label:"Tabelle ohne Überschriftenzellen",detail:node.rows.length+" Zeilen",node});
 const go=node=>{r.close();node.scrollIntoView({block:"center"});i.focus({preventScroll:true});const range=document.createRange();range.selectNode(node);const selection=getSelection();selection.removeAllRanges();selection.addRange(range)};
 r.show(h("Barrierefreiheit prüfen"),e("div",{class:"alp-feature-list"},e("p",{},issues.length?issues.length+" Hinweise gefunden.":"Keine Probleme bei den geprüften Merkmalen gefunden."),e("small",{},"Geprüft werden Überschriftenstruktur, Bildbeschreibungen und Tabellenköpfe. Dies ist keine vollständige Barrierefreiheitsprüfung."),...issues.map(issue=>e("div",{class:"alp-feature-row"},e("div",{},e("strong",{},issue.label),e("p",{},issue.detail)),e("button",{type:"button",onclick:()=>go(issue.node)},"Im Dokument zeigen"),issue.image?e("button",{type:"button",onclick:async()=>{const value=await r.ask("Bildbeschreibung",issue.node.getAttribute("alt")||"");if(value!=null){issue.node.setAttribute("alt",value.trim());i.dispatchEvent(new Event("input"));alpAccessibility()}}},"Beschreibung bearbeiten"):null))));
}
function alpReadAloud(){
 if(!("speechSynthesis" in window)||typeof SpeechSynthesisUtterance!=="function"){r.notice("Vorlesen wird von diesem Browser nicht unterstützt.");return}
 const speech=window.speechSynthesis;if(speech.speaking||speech.paused){speech.cancel();return}
 const text=V()?.toString().trim()||i.innerText.trim();if(!text){r.notice("Das Dokument enthält keinen Text.");return}
 const utterance=new SpeechSynthesisUtterance(text);utterance.lang=M.proofLanguage||i.lang||"de-AT";utterance.onerror=event=>{if(!["canceled","interrupted"].includes(event.error))r.notice("Vorlesen ist auf diesem Gerät nicht verfügbar.")};speech.speak(utterance);
}
function alpHistory(){
 const versions=Array.isArray(M.alpVersionHistory)?M.alpVersionHistory:[];
 const capture=(label,render=true)=>{const snapshot=Be();const entry={id:Date.now()+"-"+Math.random().toString(36).slice(2,7),label,created:new Date().toISOString(),snapshot};if(JSON.stringify(entry).length>3000000){r.notice("Diese Fassung ist zu groß für den lokalen Versionsspeicher.");return false}versions.unshift(entry);while(versions.length>10||JSON.stringify(versions).length>6000000)versions.pop();M.alpVersionHistory=versions;r.change();if(render)show();return true};
 const restore=async entry=>{if(M.review?.original){r.notice("Beende zuerst den aktiven Fassungsvergleich.");return}if(!await r.confirm("Diese Fassung wiederherstellen? Der aktuelle Stand wird zuvor als Version gesichert."))return;if(!capture("Vor Wiederherstellung",false))return;const snapshot=entry.snapshot;for(const key of Re){if(!Object.hasOwn(snapshot,key))continue;if(snapshot[key]==null)delete M[key];else M[key]=structuredClone(snapshot[key])}i.innerHTML=G(M.html||"");i.style.removeProperty("font-family");i.style.removeProperty("font-size");ut(i,M.defaultFont);alpApplyPage(i);Ee();j();he();te.forEach((button,index)=>button.setAttribute("aria-pressed",String(index===Number(i.dataset.orientation==="landscape"))));ie();o.textContent=a();Te();r.change();r.close();r.notice("Fassung wiederhergestellt.")};
 function show(){r.show(h("Versionsverlauf"),e("div",{class:"alp-feature-list"},e("p",{},"Bis zu 10 lokal gespeicherte Fassungen (maximal 6 MB)."),e("button",{type:"button",class:"primary",onclick:async()=>{const label=await r.ask("Name der Version","Fassung "+new Date().toLocaleString("de-AT"));if(label?.trim())capture(label.trim().slice(0,120))}},"Aktuellen Stand sichern"),...versions.map(entry=>e("div",{class:"alp-feature-row"},e("div",{},e("strong",{},entry.label),e("p",{},new Date(entry.created).toLocaleString("de-AT"))),e("button",{type:"button",onclick:()=>restore(entry)},"Wiederherstellen")))))}show();
}
let Ht={Start:''')
rep('je(`Spalte löschen`,`col-remove`)),','je(`Spalte löschen`,`col-remove`),alpButton("Tabelle sortieren","↕",alpSortTable),alpButton("Tabellenkopf","▤",alpTableHeader),alpButton("Text in Tabelle","▦",alpTextToTable),alpButton("Tabelle in Text","≡",alpTableToText)),')
rep('C(`Text`,alpButton("Inhaltsverzeichnis","≡",De),alpButton("Tabulator einfügen","⇥",Fe))','C(`Text`,alpButton("Inhaltsverzeichnis","≡",De),alpButton("Tabulator einfügen","⇥",Fe),alpButton("Datum und Uhrzeit","◷",alpDateTime))')
rep('C(`Nachverfolgung`,Ve,He)],','C(`Nachverfolgung`,Ve,He),C(`Barrierefreiheit und Sprache`,alpButton("Barrierefreiheit prüfen","✓",alpAccessibility),alpButton("Laut vorlesen","♫",alpReadAloud)),C(`Versionen`,alpButton("Versionsverlauf","◷",alpHistory))],')
# Table controls intentionally use a third compact column rather than increasing ribbon height.
s=s.replace('`0.1.28`','`0.1.29`').replace('"Version 0.1.28"','"Version 0.1.29"')
js.write_text(s)
overlay="""
@media screen {
 .suite-writer .writer-toolbar[data-writer-tab="Einfügen"] [data-group="Tabellen"] .writer-group-controls {grid-template-columns:repeat(3,max-content);grid-auto-flow:column;grid-template-rows:repeat(3,var(--ribbon-row,31px))}
 .alp-feature-list {display:grid;gap:12px;min-width:0}
 .alp-feature-list>p,.alp-feature-list>small {margin:0;color:var(--muted)}
 .alp-feature-row {display:flex;align-items:center;gap:8px;flex-wrap:wrap;border:1px solid var(--line);border-radius:8px;padding:10px;background:var(--surface)}
 .alp-feature-row>div {flex:1;min-width:150px;overflow-wrap:anywhere}
 .alp-feature-row p {font-size:12px;color:var(--muted);margin:4px 0}
 .alp-feature-row button {min-height:36px}
 .writer-bands-form .alp-check-row {display:flex;align-items:center;gap:8px}
}
"""
css.write_text(css.read_text()+"\n"+overlay)
renames={p.name:p.name.replace("-0128.","-0129.") for p in (js,css)}
for p in list(assets.glob("*.js"))+list(assets.glob("*.css"))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
data,count=re.subn(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0129-"+hashlib.sha256((s+overlay).encode()).hexdigest()[:10]+m[2],sw.read_text())
assert count==1;sw.write_text(data)
assert all((root/p).is_file() for p in json.loads(re.search(r"const files = (\[.*?\]);",data).group(1)))
print("AlpineOffice 0.1.29: optional rulers and six Writer enhancements.")
