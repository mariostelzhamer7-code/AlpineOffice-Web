"""Extend Layout, References, Mailings, Review, View and Help for AlpineWriter."""
from pathlib import Path
import re, json, hashlib, sys
root=Path(sys.argv[1]); res=Path(sys.argv[2]); assets=root/"assets"
css,=assets.glob("index-*-0123.css"); js,=assets.glob("index-*-0123.js")
docx,=assets.glob("writer-docx-*.js"); merge,=assets.glob("writer-merge-*.js"); html=root/"index.html"; sw=root/"sw.js"
source=js.read_text()
def rep(old,new):
 global source
 assert source.count(old)==1,old
 source=source.replace(old,new)
global_code=(res/"writer-layout-global.js").read_text()
rep('function Nt(e,t){',global_code+'\nfunction Nt(e,t){')
rep('let r=t.orientation===`landscape`?29.7:21;e.style.setProperty(`--margin-`+n','let r=alpPaperDims(t)[0];e.style.setProperty(`--margin-`+n')
start=source.index('function j(){let e=r.doc.data;'); end=source.index('function ee(e)',start)
source=source[:start]+'''function j(){let e=r.doc.data;i.dataset.margin=k.includes(e.margin)?e.margin:`normal`,Nt(i,e),alpLayoutPaper(i,e);let [w,h]=alpPaperDims(e),base={normal:1.4,narrow:.8,wide:2.4}[e.margin]||1.4;A.textContent="@page writer-custom { size: "+w+"cm "+h+"cm; margin: "+At.map(t=>(Mt(e.margins)?e.margins[t]:base)+"cm").join(" ")+"; }"}'''+source[end:]
start=source.index('function he(){let t=i.dataset.orientation');end=source.index('he();let _e=',start)
source=source[:start]+(res/"writer-ruler.js").read_text()+source[end:]
rep('async function We(){let{openMailMerge:e}', 'async function We(mode){let{openMailMerge:e}')
rep('e(r,M,G(i.innerHTML),Ue,e=>p(`insertText`,e))','e(r,M,G(i.innerHTML),Ue,e=>p(`insertText`,e),mode)')
# Preserve structured review metadata instead of converting objects to strings on restore.
rep('Re=[`html`,`header`,`footer`,`margin`,`orientation`,`margins`];function Be(){return Object.fromEntries(Re.map(e=>[e,M[e]||``]))}', 'Re=[`html`,`header`,`footer`,`margin`,`orientation`,`margins`,`paperSize`,`paperColumns`,`defaultFont`,`designPreset`,`designAccent`,`designSpacing`,`designPageColor`,`designPageBorder`,`writerPresetStyles`,`writerStyles`,`numberedHeadings`,`alpSources`,`alpEndnoteNumber`,`alpCaptionCounts`,`alpComments`];function Be(){return Object.fromEntries(Re.map(e=>[e,structuredClone(M[e]??null)]))}')
rep('for(let e of Re)M[e]=e===`margins`&&Mt(n[e])?{...n[e]}:typeof n[e]==`string`?n[e]:``;i.innerHTML=G(M.html),Ee()', 'for(let e of Re)if(Object.hasOwn(n,e)){if(n[e]==null)delete M[e];else M[e]=structuredClone(n[e])}i.innerHTML=G(M.html||``),i.style.removeProperty("font-family"),i.style.removeProperty("font-size"),ut(i,M.defaultFont),alpApplyPage(i),Ee()')
rep('let Ht={Start:',(res/"writer-more-tools.js").read_text()+"\nlet Ht={Start:")
start=source.index('Layout:[C(`Ausrichtung`')
end=source.index('},Ut={"Word-Datei',start)
source=source[:start]+'''Layout:[
 C(`Seite einrichten`,alpButton("Seitenränder","▤",alpMargins),alpButton("Ausrichtung","▭",alpOrientation),alpButton("Papierformat","▯",alpPaperSize),alpButton("Spalten","▥",alpColumns),alpButton("Umbrüche","↵",alpBreaks),alpButton("Benutzerdefinierte Seitenränder","⊡",()=>Pt(r,M,()=>{j();he()}))),
 C(`Absatz`,Ie(i,V),alpButton("Einzug verkleinern","⇤",()=>tt(-.5)),alpButton("Einzug vergrößern","⇥",()=>tt(.5)),alpButton("Absatz formatieren","¶",()=>ze(r,i,U()))),
 C(`Anzeigen`,alpRulerButton())],
 Referenzen:[
 C(`Inhaltsverzeichnis`,alpButton("Inhaltsverzeichnis","≡",De,"alp-large"),alpButton("Tabelle aktualisieren","↻",alpRefreshTOC),alpButton("Inhaltsverzeichnis entfernen","×",alpRemoveTOC),alpButton("Gliederung","☷",()=>L(!0))),
 C(`Endnoten`,alpButton("Endnote einfügen","¹",alpEndnote,"alp-large")),
 C(`Zitate und Literaturverzeichnis`,alpButton("Zitat einfügen","❞",alpCitation),alpButton("Quellen verwalten","▤",alpSources),alpButton("Literaturverzeichnis","▥",alpBibliography)),
 C(`Beschriftungen`,alpButton("Beschriftung einfügen","▧",alpCaption,"alp-large"))],
 Sendungen:[
 C(`Seriendruck starten`,alpButton("Seriendruck starten","✉",()=>We("start"),"alp-large")),
 C(`Empfänger`,alpButton("Empfänger auswählen","☷",()=>We("recipients"),"alp-large")),
 C(`Felder schreiben und einfügen`,alpButton("Adressblock","▤",()=>alpMergePattern(false)),alpButton("Grußzeile","✉",()=>alpMergePattern(true)),alpButton("Seriendruckfeld einfügen","{ }",()=>We("field"))),
 C(`Vorschau Ergebnisse`,alpButton("Vorschau Ergebnisse","▣",()=>We("preview"),"alp-large")),
 C(`Fertig stellen`,alpButton("Fertig stellen und zusammenführen","⇩",()=>We("finish"),"alp-large"))],
 Überprüfen:[
 C(`Dokumentprüfung`,alpToggle("Rechtschreibprüfung","ABC",()=>i.spellcheck,()=>{M.proofEnabled=!i.spellcheck;i.spellcheck=M.proofEnabled;r.change()}),alpButton("Wörter zählen","123",alpStats)),
 C(`Sprache`,alpButton("Sprache festlegen","A",alpProofLanguage,"alp-large")),
 C(`Kommentare`,alpButton("Neuer Kommentar","＋",alpNewComment),alpButton("Kommentare anzeigen","☷",alpCommentList)),
 C(`Nachverfolgung`,Ve,He)],
 Ansicht:[
 C(`Ansichten`,alpButton("Lesemodus","◫",Le,"alp-large"),alpButton("Drucklayout","▯",()=>alpSetWidth(false)),alpButton("Weblayout","↔",()=>alpSetWidth(true)),alpButton("Druckvorschau","▤",()=>r.openPrint())),
 C(`Anzeigen`,alpRulerButton(),alpToggle("Navigationsbereich","☷",()=>!I.hidden,()=>L(I.hidden)),alpToggle("Gitternetzlinien","▦",()=>i.hasAttribute("data-alp-grid"),()=>i.toggleAttribute("data-alp-grid"))),
 C(`Zoom`,alpButton("Zoom","⌕",alpZoom),alpButton("100 %","100",()=>{M.alpZoom=1;_e.style.setProperty("--alp-zoom",1);r.change()}),alpButton("Seitenbreite","↔",()=>alpSetWidth(true))),
 C(`Absatzmarken`,alpToggle("Absatzmarken und Tabulatoren","¶",()=>i.hasAttribute("data-marks"),()=>{z.click();$e.setAttribute("aria-pressed",z.getAttribute("aria-pressed"))}))],
 Hilfe:[
 C(`Hilfe`,alpButton("AlpineWriter-Hilfe","?",alpHelp,"alp-large"),alpButton("Tastenkürzel","⌨",alpShortcuts),alpButton("Über AlpineWriter","ⓘ",alpAbout))]'''+source[end:]
rep('Nt(t,M),t.lang=i.lang,t.innerHTML=G(i.innerHTML)', 'Nt(t,M),alpLayoutPaper(t,M),t.lang=i.lang,t.innerHTML=G(i.innerHTML)')
rep('`0.1.23`','`0.1.24`')
js.write_text(source)
# Paper size and columns in native DOCX section properties.
d=docx.read_text()
old='size:{width:11906,height:16838,orientation:o?rs.LANDSCAPE:rs.PORTRAIT}'
new='size:{width:({A5:8391,Letter:12240,Legal:12240}[e.paperSize]||11906),height:({A5:11906,Letter:15840,Legal:20160}[e.paperSize]||16838),orientation:o?rs.LANDSCAPE:rs.PORTRAIT}'
assert d.count(old)==1;d=d.replace(old,new)
old='pageBorderLeft:b}})():void 0}},headers:e.header?'
new='pageBorderLeft:b}})():void 0},column:[2,3].includes(e.paperColumns)?{count:e.paperColumns,space:567}:void 0},headers:e.header?'
assert d.count(old)==1;docx.write_text(d.replace(old,new))
# Each mail-merge ribbon entry opens its relevant existing workflow control.
m=merge.read_text();old='function d(n,c,l,d,f){';assert m.count(old)==1;m=m.replace(old,'function d(n,c,l,d,f,mode){')
old='y&&k()}export{d as openMailMerge}'
new='y&&k(),requestAnimationFrame(()=>{let target=mode===`recipients`||!y?m:mode===`field`?g:mode===`preview`?h:mode===`finish`?E:m;target?.focus()})}export{d as openMailMerge}'
assert m.count(old)==1;merge.write_text(m.replace(old,new))
overlay=(res/"writer-more-tabs.css").read_text();css.write_text(css.read_text()+"\n"+overlay)
renames={p.name:p.name.replace("-0123.","-0124.") for p in (js,css)}
for p in (docx,merge):renames[p.name]=p.stem+"-0124"+p.suffix
for path in list(assets.glob("*.js"))+list(assets.glob("*.css"))+[html,sw]:
 data=path.read_text();new=data
 for old,replaced in renames.items():new=new.replace(old,replaced)
 if new!=data:path.write_text(new)
for p in (js,css,docx,merge):p.rename(p.with_name(renames[p.name]))
data,count=re.subn(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-tabs-0124-"+hashlib.sha256((overlay+source).encode()).hexdigest()[:10]+m[2],sw.read_text())
assert count==1;sw.write_text(data)
files=json.loads(re.search(r"const files = (\[.*?\]);",data).group(1));assert all((root/p).is_file() for p in files)
assert all((assets/replacement).is_file() for replacement in renames.values())
print("AlpineOffice 0.1.24: extended Writer tabs, ruler, DOCX and verified cache resources.")
