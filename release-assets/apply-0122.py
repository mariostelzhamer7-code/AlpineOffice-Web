"""Reproducible Writer design tools and Insert ribbon redesign for 0.1.21."""
from pathlib import Path
import hashlib,json,re,sys

root=Path(sys.argv[1]); overlay=Path(sys.argv[2]).read_text(); helpers=Path(sys.argv[3]).read_text()
assets=root/"assets"; html=root/"index.html"; sw=root/"sw.js"
css,=assets.glob("index-*-0121.css"); js,=assets.glob("index-*-0121.js"); docx,=assets.glob("writer-docx-*.js")
source=js.read_text()
def replace(old,new):
    global source
    assert source.count(old)==1,old
    source=source.replace(old,new)
replace('let Ht={Start:',helpers+'\nlet Ht={Start:')
start=source.index('Einfügen:[C(`Tabellen`')
end=source.index('Layout:[C(',start)
source=source[:start]+'''Einfügen:[
 C(`Seiten`,alpButton("Leere Seite","▯",()=>p(`insertHTML`,`<hr data-page-break><p><br></p><hr data-page-break><p><br></p>`)),S(h(`Seitenumbruch`),`insertHTML`,`<hr data-page-break><p><br></p>`),S(h(`Trennlinie`),`insertHorizontalRule`)),
 C(`Tabellen`,alpButton("Tabelle einfügen","▦",()=>It(r,e=>p(`insertHTML`,e)),"alp-large"),je(`Zeile darunter einfügen`,`row-add`),je(`Spalte rechts einfügen`,`col-add`),je(`Zeile löschen`,`row-remove`),je(`Spalte löschen`,`col-remove`)),
 C(`Illustrationen`,alpButton("Bild einfügen","▧",()=>{oe.value=``,oe.click()},"alp-large"),alpButton("Bild formatieren","◩",()=>kt(r,s,()=>i.dispatchEvent(new Event(`input`))))),
 C(`Links`,alpButton("Link einfügen","↗",ne,"alp-large")),
 C(`Kopf- und Fußzeile`,alpButton("Kopf- und Fußzeile","☷",ae,"alp-large")),
 C(`Text`,alpButton("Inhaltsverzeichnis","≡",De),alpButton("Tabulator einfügen","⇥",Fe)),
 C(`Symbole`,alpButton("Symbol","Ω",alpSymbolChooser,"alp-large"),S(h(`Geschütztes Leerzeichen`),`insertText`,`\\xA0`),S(h(`Gedankenstrich`),`insertText`,`–`))],
 Entwurf:[
 C(`Designs`,alpButton("Designs","▦",alpDesignChooser,"alp-large")),
 C(`Dokumentformatierung`,...alpDesignSets.map(set=>alpDesignCard(set))),
 C(`Designoptionen`,alpButton("Farben","▨",alpColorChooser),alpButton("Schriftarten","Aa",alpFontChooser),alpButton("Zeilenabstand","↕",alpSpacingChooser)),
 C(`Formatvorlagen`,alpButton("Absatz","Aa",()=>vt(`p`)),alpButton("Überschrift","H1",()=>vt(`h1`,V(),1)),alpButton("Unterüberschrift","H2",()=>vt(`h2`,V(),2)),alpButton("Zitat","❝",()=>vt(`blockquote`))),
 C(`Textfarben`,ot(),st()),
 C(`Seitenhintergrund`,alpButton("Seitenfarbe","▧",()=>alpPageChooser()),alpButton("Seitenrahmen","□",()=>alpPageChooser(true)))],
 '''+source[end:]
replace('ut(t,M.defaultFont),requestAnimationFrame','ut(t,M.defaultFont),alpApplyPage(t),requestAnimationFrame')
replace('`0.1.21`','`0.1.22`')
js.write_text(source)
# Existing DOCX library supports document background and page-border properties.
d=docx.read_text()
old='header:200,footer:200}}},headers:e.header?'
new='header:200,footer:200},borders:/^#[0-9a-f]{6}$/i.test(e.designPageBorder||``)?(()=>{let b={style:`single`,size:9,space:16,color:e.designPageBorder.slice(1)};return{pageBorders:{offsetFrom:`page`},pageBorderTop:b,pageBorderRight:b,pageBorderBottom:b,pageBorderLeft:b}})():void 0}},headers:e.header?'
assert d.count(old)==1
d=d.replace(old,new)
old='new Wf({styles:{default:l(r)?'
new='new Wf({background:/^#[0-9a-f]{6}$/i.test(e[0]?.data?.designPageColor||``)?{color:e[0].data.designPageColor.slice(1)}:void 0,styles:{default:l(r)?'
assert d.count(old)==1
docx.write_text(d.replace(old,new))
css.write_text(css.read_text()+"\n"+overlay)
renames={p.name:p.name.replace("-0121.","-0122.") for p in (css,js)}
renames[docx.name]=docx.stem+"-0122"+docx.suffix
for path in list(assets.glob("*.js"))+list(assets.glob("*.css"))+[html,sw]:
    data=path.read_text();new=data
    for old,replaced in renames.items():new=new.replace(old,replaced)
    if new!=data:path.write_text(new)
for p in (css,js,docx):p.rename(p.with_name(renames[p.name]))
data,count=re.subn(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-design-0122-"+hashlib.sha256((overlay+helpers).encode()).hexdigest()[:10]+m[2],sw.read_text())
assert count==1
sw.write_text(data)
cache_files=json.loads(re.search(r"const files = (\[.*?\]);",data).group(1))
assert all((root/p).is_file() for p in cache_files)
assert all((assets/replacement).is_file() for replacement in renames.values())
print("AlpineOffice 0.1.22: design controls, Insert ribbon, verified offline files.")
