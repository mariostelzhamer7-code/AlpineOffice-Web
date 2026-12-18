from pathlib import Path
import sys,re,hashlib,json
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0156.js'));css=next(assets.glob('index-*-0156.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a))
 s=s.replace(a,b)
# Use the existing vector icon renderer, extending the original Alpine icon family.
icons={}
def add(names,path):
 for name in names.split('|'):icons[name]=path
add("AlpineWriter-Hilfe|Writer-Hilfe","M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zm-3-12a3 3 0 1 1 5 2.2c-1.6 1-2 1.8-2 3.3m0 3h.01")
add("Über AlpineWriter|Dokumenteigenschaften","M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zm0-11v7m0-10h.01")
add("Tastenkürzel","M3 6h18v12H3zm3 3h1m3 0h1m3 0h1m3 0h1M6 12h1m3 0h1m3 0h1m3 0h1M8 15h8")
add("Automatisierungen","M4 5h16v14H4zm0 4h16m-12 3 3 2-3 2m5 0h4")
add("PDF-Datei speichern|Word mit Änderungen speichern","M5 3h9l5 5v13H5zM14 3v5h5M8 12h8m-8 4h8")
add("Deckblatt","M5 3h14v18H5zm3 4h8m-8 3h8m-8 6h5")
add("Leere Seite|Papierformat|Drucklayout|Abschnitte bearbeiten|A4-Ansicht","M5 3h14v18H5z")
add("Ausrichtung|Querformat","M3 5h18v14H3zm4 4h10m-10 4h10")
add("Seitenränder|Benutzerdefinierte Seitenränder","M5 3h14v18H5zm3 4h8v10H8")
add("Tabelle einfügen|Tabellenformatierung|Text in Tabelle","M3 4h18v16H3zm0 5h18m-18 5h18M9 4v16m6-16v16")
add("Tabellenkopf","M3 4h18v16H3zm0 5h18m-18 5h18M9 9v11m6-11v11")
add("Zeile darunter einfügen|Spalte rechts einfügen|Zellen verbinden","M3 4h18v16H3zm0 8h18M12 4v16m-3-8h6m-3-3v6")
add("Zeile löschen|Spalte löschen|Zellen teilen","M3 4h18v16H3zm0 8h18M12 4v16m-3-8h6")
add("Bild einfügen|Bildformatvorlagen|Bilder auswählen|Bild formatieren|Seitenfarbe","M3 4h18v16H3zm3 13 5-6 4 4 2-2 4 4M8 9h.01")
add("Bild bearbeiten|Grafik bearbeiten","M4 16l12-12 4 4L8 20H4zM14 6l4 4")
add("Bild verschieben","M12 3v18M3 12h18M9 6l3-3 3 3m-6 12 3 3 3-3M6 9l-3 3 3 3m12-6 3 3-3 3")
add("Formen","M3 4h10v10H3zm11 8a5 5 0 1 1 0 10 5 5 0 0 1 0-10")
add("Textfeld","M3 4h18v16H3zm5 4h8m-4 0v9m-3 0h6")
add("Diagramm","M4 4v16h16M8 17V11m4 6V7m4 10V4")
add("SmartArt","M9 3h6v5H9zm-6 13h6v5H3zm12 0h6v5h-6zM12 8v4M6 16v-4h12v4")
add("Link einfügen|Querverweis","M10 14l4-4m-6 6-1 1a4 4 0 0 1-6-6l4-4a4 4 0 0 1 6 0m2 2 1-1a4 4 0 0 1 6 6l-4 4a4 4 0 0 1-6 0")
add("Textmarke einfügen|Textmarken verwalten","M6 3h12v18l-6-4-6 4z")
add("Kopf- und Fußzeile|Fußzeile – drei Bereiche","M5 3h14v18H5zm3 4h8m-8 10h8")
add("Inhaltsverzeichnis|Gliederung|Literaturverzeichnis|Quellen verwalten|Fußnoten verwalten|Tabelle in Text","M4 5h2m3 0h11M4 10h2m3 0h11M4 15h2m3 0h11M4 20h2m3 0h11")
add("Datum und Uhrzeit|Versionsverlauf","M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zm0-15v6l4 2")
add("Dokumentfeld einfügen|Seriendruckfeld einfügen","M9 4H5v7l-2 1 2 1v7h4m6-16h4v7l2 1-2 1v7h-4")
add("Spalten","M4 4h16v16H4zm8 0v16")
add("Seitenrahmen","M4 4h16v16H4zm3 3h10v10H7z")
add("Wasserzeichen","M5 3h14v18H5zm2 13 5-8 5 8M9 13h6")
add("Seriendruck starten|Grußzeile|Adressblock","M3 5h18v14H3zm0 0 9 8 9-8")
add("Empfänger auswählen","M4 4h16v16H4zm4 5h1m4 0h4m-9 4h1m4 0h4m-9 4h1m4 0h4")
add("Vorschau Ergebnisse|Druckvorschau","M3 12s4-6 9-6 9 6 9 6-4 6-9 6-9-6-9-6zm9 3a3 3 0 1 0 0-6 3 3 0 0 0 0 6")
add("Fertig stellen und zusammenführen","M5 4h14v16H5zm3 9 3 3 6-7")
add("Neuer Kommentar|Kommentare anzeigen","M3 4h18v12H9l-5 4v-4H3zm5 5h8m-8 4h5")
add("Rechtschreibung und Grammatik|Wörterbuchprüfung (Deutsch)|Barrierefreiheit prüfen","M4 12l4 4 8-10m-4 13h8")
add("Thesaurus|Lesemodus","M3 5c4-1 7 0 9 2 2-2 5-3 9-2v14c-4-1-7 0-9 2-2-2-5-3-9-2zm9 2v14")
add("Änderungen markieren","M4 7h16M4 12h9m-9 5h16m-4-7 4 4-4 4")
add("Zoom|Suchen","M14 14l6 6M16 10a6 6 0 1 1-12 0 6 6 0 0 1 12 0z")
add("Seitenbreite|AutoAnpassen|Weblayout","M3 5v14m18-14v14M3 12h18m-14-4-4 4 4 4m10-8 4 4-4 4")
add("Lineal|Vertikales Lineal","M3 7h18v10H3zm4 0v5m4-5v3m4-3v5m4-5v3")
add("Formeln aktualisieren|Tabelle aktualisieren","M20 5v5h-5M4 19v-5h5M4 10a8 8 0 0 1 14-4l2 4M20 14a8 8 0 0 1-14 4l-2-4")
add("Linksbündig","M4 5h16M4 10h10M4 15h16M4 20h10")
add("Zentriert","M4 5h16M7 10h10M4 15h16M7 20h10")
add("Rechtsbündig","M4 5h16M10 10h10M4 15h16M10 20h10")
add("Blocksatz","M4 5h16M4 10h16M4 15h16M4 20h16")
add("Aufzählung","M4 6h.01M4 12h.01M4 18h.01M8 6h12M8 12h12M8 18h12")
add("Nummerierung","M3 4h1v5M3 9h3M3 13h3l-3 5h3M9 6h11M9 12h11M9 18h11")
add("Rückgängig","M9 4l-5 5 5 5M4 9h10a5 5 0 0 1 0 10h-3")
add("Wiederholen","M15 4l5 5-5 5m5-5H10a5 5 0 0 0 0 10h3")
add("Gehe zu","M4 5h10v14H4zm10 7h7m-3-3 3 3-3 3")
add("Absatzschattierung","M4 4h16v16H4zm3 12 5-8 5 8")
add("Weitere Optionen","M5 12h.01M12 12h.01M19 12h.01")
rep('function l(e){let t=c[e];','Object.assign(c,'+json.dumps(icons,ensure_ascii=False,separators=(',',':'))+');function l(e){let t=c[e];')
rep('class:"writer-tile-icon","aria-hidden":"true"},icon),e("span",{class:"alp-ribbon-caption"}','class:"writer-tile-icon","aria-hidden":"true"},l(label)||icon),e("span",{class:"alp-ribbon-caption"}')
rep('r.prepend(e(`span`,{class:`writer-tile-icon`,"aria-hidden":`true`},i))','r.prepend(e(`span`,{class:`writer-tile-icon`,"aria-hidden":`true`},l(t)||i))')
# Style preview sample (not the document text) uses a shorter, legible sample.
for a in ['W(`Absatz`,`Alpin`','W(`Ohne Abstand`,`Alpin`','W(`Titel`,`Alpin`','W(`Untertitel`,`Alpin`','W(`Zitat`,`Alpin`']:
 rep(a,a.replace('Alpin','Aa'))
rep('class:`writer-heading-sample`,"aria-hidden":`true`},`Alpin`)','class:`writer-heading-sample`,"aria-hidden":`true`},`Aa`)')
s=s.replace('`0.1.56`','`0.1.57`').replace('"Version 0.1.56"','"Version 0.1.57"');js.write_text(s)
css.write_text(css.read_text()+'''
@media screen{
 /* Use one icon cell and one text size for regular ribbon commands. */
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]) :is(.writer-tile-icon,.start-icon,.writer-output-symbol){
  display:inline-flex;align-items:center;justify-content:center;flex-shrink:0;
  inline-size:18px;block-size:18px;min-inline-size:18px;font-size:15px;line-height:1;
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]) :is(.writer-tile-icon,.start-icon,.writer-output-symbol) .writer-line-icon{
  inline-size:17px;block-size:17px;flex-shrink:0
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]) :is(.alp-large,.start-tool-main) :is(.writer-tile-icon,.start-icon){
  inline-size:26px;block-size:26px;font-size:23px
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]) :is(.alp-large,.start-tool-main) .writer-line-icon{
  inline-size:25px;block-size:25px
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab="Start"] .writer-output-caption{font-size:12px;line-height:1.2}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Start"] .writer-output-symbol{border-radius:3px}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Start"] .start-tool-label{line-height:1.2}
 /* Two fixed text lines, without their bounding boxes intersecting. */
 .suite.suite-writer .writer-toolbar[data-writer-tab="Start"] .start-style-board{align-items:start;gap:4px;max-width:100%}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Start"] .start-style-board :is(.start-style-gallery,.writer-heading-gallery){
  grid-auto-rows:26px;gap:2px;align-items:stretch
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab="Start"] .start-style-board .start-style-gallery{grid-template-columns:repeat(2,48px)}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Start"] .start-style-board .writer-heading-gallery{grid-template-columns:repeat(4,38px)}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Start"] .start-style-board :is(.start-style-gallery>button,.writer-heading-card){
  box-sizing:border-box;min-height:26px;height:26px;padding:1px 3px;grid-template-rows:12px 10px;gap:0;align-content:center;justify-items:start;overflow:hidden
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab="Start"] .start-style-board :is(.start-style-gallery .start-icon,.writer-heading-sample){
  display:block;min-inline-size:0;inline-size:100%;block-size:12px;max-block-size:12px;line-height:12px;font-size:11px;align-self:start;overflow:hidden;white-space:nowrap;letter-spacing:normal
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab="Start"] .start-style-board :is(.start-tool-label,.writer-heading-caption){
  display:block;inline-size:100%;block-size:10px;max-block-size:10px;line-height:10px;font-size:9px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;align-self:start
 }
 /* The help tab is a balanced row of four matching tiles, not a scattered list. */
 .suite.suite-writer .writer-toolbar[data-writer-tab="Hilfe"] .writer-group-controls{
  grid-template-columns:repeat(4,minmax(0,1fr))!important;grid-template-rows:73px!important;grid-auto-flow:row!important;
  grid-auto-columns:auto;gap:8px;align-items:stretch;justify-items:stretch;justify-content:stretch;max-width:100%
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab="Hilfe"] .writer-group-controls>button{
  grid-row:1!important;grid-column:auto!important;height:73px!important;width:100%!important;min-width:0!important;
  display:flex!important;flex-direction:column;justify-content:center!important;align-items:center!important;
  align-self:stretch!important;white-space:normal!important;text-align:center!important;gap:5px!important;
  padding:4px 8px!important;font-size:13px!important;font-weight:500;border-radius:4px;background:color-mix(in srgb,var(--module) 3%,var(--surface));border:1px solid var(--line)
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab="Hilfe"] .writer-group-controls>button:hover{background:color-mix(in srgb,var(--module) 10%,var(--surface))}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Hilfe"] .writer-group-controls>button .writer-tile-icon{
  inline-size:27px!important;block-size:27px!important;flex:0 0 27px!important
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab="Hilfe"] .writer-group-controls>button .writer-line-icon{inline-size:25px!important;block-size:25px!important}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Hilfe"] .writer-group-controls>button .alp-ribbon-caption{line-height:1.15;white-space:normal}
}
''')
renames={p.name:p.name.replace('-0156.','-0157.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0157-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],sw.read_text()))
