/* Extended Writer tabs: real local document operations. */
function alpToggle(label,icon,active,action){
  let button=alpButton(label,icon,()=>{action();button.setAttribute("aria-pressed",String(active()))});
  button.setAttribute("aria-pressed",String(active()));return button;
}
function alpRulerButton(){
  return alpToggle("Lineal","⊢",()=>!P.hidden,()=>{P.hidden=!P.hidden;M.showRuler=!P.hidden;Me.setAttribute("aria-pressed",String(!P.hidden));r.change()});
}
function alpMargins(){
  alpChoice("Seitenränder",[[ "normal","Normal – 1,4 cm"],["narrow","Schmal – 0,8 cm"],["wide","Breit – 2,4 cm"],["custom","Benutzerdefinierte Seitenränder"]],value=>{if(value==="custom")Pt(r,M,()=>{j();he()});else{ee(value);he()}});
}
function alpOrientation(){
  alpChoice("Ausrichtung",[["portrait","Hochformat"],["landscape","Querformat"]],value=>te[value==="landscape"?1:0].click());
}
function alpPaperSize(){
  alpChoice("Papierformat",[["A4","A4 (21 × 29,7 cm)"],["A5","A5 (14,8 × 21 cm)"],["Letter","Letter (21,59 × 27,94 cm)"],["Legal","Legal (21,59 × 35,56 cm)"]],value=>{M.paperSize=value;j();he();r.change()});
}
function alpColumns(){
  alpChoice("Spalten",[[1,"Eine Spalte"],[2,"Zwei Spalten"],[3,"Drei Spalten"]],value=>{M.paperColumns=value;j();r.change()});
}
function alpBreaks(){
  alpChoice("Umbrüche",[["page","Seitenumbruch"],["line","Zeilenumbruch"]],value=>p("insertHTML",value==="page"?'<hr data-page-break><p><br></p>':'<br>'));
}
function alpRemoveTOC(){
  const toc=i.querySelector("[data-alpine-toc]");
  if(toc){toc.remove();i.dispatchEvent(new Event("input"));}else r.notice(h("Kein Inhaltsverzeichnis vorhanden."));
}
function alpRefreshTOC(){if(i.querySelector("[data-alpine-toc]")){Ee();i.dispatchEvent(new Event("input"));r.notice(h("Inhaltsverzeichnis aktualisiert."))}else De()}
async function alpEndnote(){
  const range=U(),text=await r.ask(h("Endnote"),"");
  if(!text?.trim())return;
  const num=Number.isInteger(M.alpEndnoteNumber)?M.alpEndnoteNumber+1:1;
  M.alpEndnoteNumber=num;
  p("insertHTML",e("sup",{}, "["+num+"]").outerHTML,range);
  i.append(e("p",{},e("strong",{},"["+num+"] "),text.trim()));
  i.dispatchEvent(new Event("input"));
  r.notice(h("Endnote am Dokumentende eingefügt."));
}
function alpCitation(){
  const range=U();
  const author=e("input",{required:true,maxlength:150,"aria-label":h("Autor")}), title=e("input",{required:true,maxlength:250,"aria-label":h("Titel")}), year=e("input",{maxlength:12,"aria-label":h("Jahr")}),url=e("input",{type:"url",maxlength:400,"aria-label":"URL"});
  const form=e("form",{class:"writer-bands-form",onsubmit:ev=>{
    ev.preventDefault();const record={author:author.value.trim(),title:title.value.trim(),year:year.value.trim(),url:url.value.trim()};
    if(!record.author||!record.title)return;
    M.alpSources=Array.isArray(M.alpSources)?M.alpSources:[];
    if(!M.alpSources.some(s=>JSON.stringify(s)===JSON.stringify(record)))M.alpSources.push(record);
    r.close();p("insertText","("+record.author+(record.year?", "+record.year:"")+")",range);r.change()
  }},e("label",{},h("Autor"),author),e("label",{},h("Titel"),title),e("label",{},h("Jahr"),year),e("label",{},"URL",url),e("button",{type:"submit",class:"primary"},h("Zitat einfügen")));
  r.show(h("Quelle erstellen"),form);
}
function alpSources(){
  const sources=Array.isArray(M.alpSources)?M.alpSources:[];
  function open(){r.show(h("Quellen verwalten"),e("div",{class:"writer-choice-list"},sources.length?sources.map((source,index)=>e("div",{class:"alp-source-row"},e("span",{},source.author+" – "+source.title+(source.year?" ("+source.year+")":"")),e("button",{type:"button",onclick:()=>{sources.splice(index,1);M.alpSources=sources;r.change();open()}},h("Entfernen")))):e("p",{},h("Noch keine Quellen.")),e("button",{type:"button",onclick:()=>{r.close();alpCitation()}},h("Neue Quelle"))))}
  open();
}
function alpBibliography(){
  const sources=Array.isArray(M.alpSources)?M.alpSources:[];
  if(!sources.length){r.notice(h("Erstelle zuerst eine Quelle."));return}
  const list=e("div",{},e("h2",{},h("Literaturverzeichnis")),...sources.map(source=>e("p",{},source.author+(source.year?" ("+source.year+")":"")+". "+source.title+(source.url?". "+source.url:""))));
  p("insertHTML",list.innerHTML,U())
}
function alpCaption(){
  const range=U();
  const kind=e("select",{"aria-label":"Beschriftung"},["Abbildung","Tabelle","Gleichung"].map(label=>e("option",{value:label},h(label))));
  const text=e("input",{maxlength:200,"aria-label":"Beschriftungstext"});
  r.show(h("Beschriftung einfügen"),e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();M.alpCaptionCounts=M.alpCaptionCounts||{};let num=(M.alpCaptionCounts[kind.value]||0)+1;M.alpCaptionCounts[kind.value]=num;r.close();p("insertHTML",e("p",{},e("strong",{},kind.value+" "+num+": "),text.value).outerHTML,range)}},e("label",{},h("Bezeichnung"),kind),e("label",{},h("Beschriftung"),text),e("button",{type:"submit",class:"primary"},h("Einfügen"))));
}
function alpMergePattern(greeting){
  if(!Ue.list?.columns?.length){We("recipients");return}
  const range=U(),columns=Ue.list.columns;
  const fields=e("div",{class:"writer-choice-list"},columns.map(name=>e("label",{},e("input",{type:"checkbox",value:name}),name)));
  r.show(h(greeting?"Grußzeile":"Adressblock"),e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();const selected=[...fields.querySelectorAll("input:checked")].map(el=>"{{"+el.value+"}}");if(!selected.length)return;r.close();p("insertText",(greeting?"Guten Tag "+selected.join(" ")+",":selected.join("\n")),range)}},fields,e("button",{type:"submit",class:"primary"},h("Einfügen"))));
}
function alpStats(){
  const text=i.innerText.trim(),words=text?text.split(/\s+/u).length:0,selection=V()?.toString().trim()||"";
  const values=[["Wörter",words],["Zeichen mit Leerzeichen",text.length],["Zeichen ohne Leerzeichen",text.replace(/\s/gu,"").length],["Absätze",text?Math.max(1,i.querySelectorAll("p,h1,h2,h3,h4,h5,h6,blockquote").length):0],["Wörter in Auswahl",selection?selection.split(/\s+/u).length:0]];
  r.show(h("Wörter zählen"),e("dl",{class:"alp-statistics"},values.flatMap(([label,value])=>[e("dt",{},h(label)),e("dd",{},String(value))])));
}
function alpProofLanguage(){
  alpChoice("Sprache",[["de-AT","Deutsch (Österreich)"],["de-DE","Deutsch (Deutschland)"],["en-US","Englisch (USA)"],["en-GB","Englisch (UK)"],["fr-FR","Französisch"],["it-IT","Italienisch"],["es-ES","Spanisch"]],lang=>{M.proofLanguage=lang;i.lang=lang;r.change()})
}
function alpCommentList(){
  const comments=Array.isArray(M.alpComments)?M.alpComments:[];
  function render(){r.show(h("Kommentare"),e("div",{class:"writer-choice-list"},comments.length?comments.map((comment,index)=>e("div",{class:"alp-source-row"},e("div",{},e("strong",{},comment.quote||h("Dokument")),e("p",{},comment.text)),e("button",{type:"button",onclick:()=>{comments.splice(index,1);M.alpComments=comments;r.change();render()}},h("Entfernen")))):e("p",{},h("Keine Kommentare.")),e("button",{type:"button",onclick:()=>{r.close();alpNewComment()}},h("Neuer Kommentar"))))}
  render()
}
async function alpNewComment(){
  const quote=V()?.toString().trim().slice(0,160)||"",text=await r.ask(h("Neuer Kommentar"),"");
  if(!text?.trim())return;
  M.alpComments=Array.isArray(M.alpComments)?M.alpComments:[];
  M.alpComments.push({quote,text:text.trim().slice(0,2000),created:new Date().toISOString()});
  r.change();r.notice(h("Kommentar gespeichert."));
}
function alpZoom(){
  alpChoice("Zoom",[[.5,"50 %"],[.75,"75 %"],[1,"100 %"],[1.25,"125 %"],[1.5,"150 %"]],value=>{M.alpZoom=value;_e.style.setProperty("--alp-zoom",value);r.change()})
}
function alpSetWidth(full){_e.dataset.width=full?"full":"page";M.alpFullWidth=full;r.change()}
function alpHelp(){
  r.show(h("AlpineWriter-Hilfe"),e("div",{class:"alp-help-content"},
    ...[["Start","Text formatieren, suchen und exportieren."],["Einfügen","Tabellen, Bilder, Links, Seiten und Symbole einfügen."],["Entwurf","Designs, Schriftarten und Seitenhintergrund wählen."],["Layout","Seitenränder, Papierformat und Spalten einstellen. Am Lineal die Randmarken ziehen."],["Referenzen","Inhaltsverzeichnis, Endnoten, Quellen und Beschriftungen."],["Sendungen","Empfängerliste importieren, Felder einfügen und Serienbriefe exportieren."],["Überprüfen","Kommentare, Wörter zählen, Rechtschreibprüfung des Browsers und Fassungsvergleich."],["Ansicht","Zoom, Lineal, Gliederung und Leseansicht."]].map(([title,desc])=>e("section",{},e("h3",{},h(title)),e("p",{},h(desc))))));
}
function alpShortcuts(){
  r.show(h("Tastenkürzel"),e("dl",{class:"alp-statistics"},...[
    ["Speichern","Strg / Cmd + S"],["Datei öffnen","Strg / Cmd + O"],["Suchen","Strg / Cmd + F"],["Fett","Strg / Cmd + B"],["Kursiv","Strg / Cmd + I"],["Unterstrichen","Strg / Cmd + U"],["Rückgängig","Strg / Cmd + Z"],["Schriftoptionen","Strg / Cmd + D"]
  ].flatMap(([label,key])=>[e("dt",{},h(label)),e("dd",{},key)])));
}
function alpAbout(){r.show(h("Über AlpineWriter"),e("div",{class:"alp-help-content"},e("h3",{},"AlpineOffice – AlpineWriter"),e("p",{},"Version 0.1.24"),e("p",{},"IT Return GmbH · Österreich"),e("p",{},h("Dokumente werden lokal gespeichert. Einige erweiterte Funktionen von Microsoft Word werden noch nicht unterstützt."))))}
P.hidden=M.showRuler===false;Me.setAttribute("aria-pressed",String(!P.hidden));
if(M.proofLanguage)i.lang=M.proofLanguage;
i.spellcheck=M.proofEnabled!==false;
if([.5,.75,1,1.25,1.5].includes(M.alpZoom))_e.style.setProperty("--alp-zoom",M.alpZoom);
if(M.alpFullWidth)_e.dataset.width="full";
