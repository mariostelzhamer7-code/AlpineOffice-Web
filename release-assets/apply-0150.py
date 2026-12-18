from pathlib import Path
import sys,re,hashlib,json
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0149.js'));css=next(assets.glob('index-*-0149.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
# ODT imports and exports remain fully local.
rep('if(/\\.do(?:c|t)x$/i.test(t.name)){let{importDocx:e}', 'if(/\\.odt$/i.test(t.name)){const {importOdt}=await import("./odt-0150.js");const data=await importOdt(await t.arrayBuffer());data.html=G(data.html);await Q("writer",n,data);Z("ODT als lokale Kopie geöffnet. "+(data.alpOdtSkipped?"Einige komplexe Elemente wurden nicht übernommen.":"Komplexe Formatierungen können abweichen."));return}if(/\\.do(?:c|t)x$/i.test(t.name)){let{importDocx:e}')
rep('.alpine,.txt,.csv,.tsv,.pdf,.docx,.dotx,.xlsx', '.alpine,.txt,.csv,.tsv,.pdf,.docx,.dotx,.odt,.xlsx')
rep('let Ht={Start:', 'let Ht={Start:') if False else None
rep('},"Text (.txt)":()=>n(r.name+', '},"LibreOffice-Datei (.odt)":async()=>{if(M.review?.original)throw Error("Bitte Änderungen erst übernehmen oder verwerfen.");const {exportOdt}=await import("./odt-0150.js");n(r.name+".odt",await exportOdt(M,G(i.innerHTML)),"application/vnd.oasis.opendocument.text");r.notice("ODT gespeichert. Erweiterte Word- und Alpine-Funktionen können beim Export abweichen.")},"Text (.txt)":()=>n(r.name+')
rep('["↓","⇩","✎","▤","W","W","T","‹›","▤"][index]', '["↓","⇩","✎","▤","W","W","O","T","‹›","▤"][index]')
rep('"Als wiederverwendbare Word-Vorlage","Text ohne Formatierung"', '"Als wiederverwendbare Word-Vorlage","Als OpenDocument-Text für LibreOffice","Text ohne Formatierung"')
# Compact writer-specific title bar.
rep('e(`header`,{class:`work-title`},zn(n.kind),e(`div`,{},e(`small`,{},r),e(`h1`,{},n.title)),t(h(`Speichern`),$(()=>or(n)),{class:`primary`}))','e(`header`,{class:`work-title`+(y?" alp-work-title":"" )},zn(n.kind),e(`div`,{class:y?"alp-work-title-text":null},e(`small`,{},r),e(`h1`,{title:n.title},n.title)),t(h(`Speichern`),$(()=>or(n)),{class:y?"primary alp-work-save":"primary",title:h("Speichern")}))')
# More practical equation builder: formatted fractions, powers and indexed variables, editable HTML rather than flattened image.
start=s.index('function alpEquation(){');end=s.index('function alpFooterValues',start)
s=s[:start]+'''function alpEquation(){
 const sel=V(),kind=e("select",{"aria-label":"Formeltyp"},...[["text","Freie Formel"],["fraction","Bruch"],["power","Potenz"],["index","Index"],["root","Wurzel"],["sum","Summe"]].map(([value,label])=>e("option",{value},label))),a=e("input",{maxlength:300,"aria-label":"Erster Formelausdruck",value:sel?.toString()||""}),b=e("input",{maxlength:300,"aria-label":"Zweiter Formelausdruck"}),c=e("input",{maxlength:300,"aria-label":"Dritter Formelausdruck"}),la=e("label",{},"Ausdruck",a),lb=e("label",{},"Zweiter Ausdruck",b),lc=e("label",{},"Dritter Ausdruck",c),preview=e("div",{class:"alp-equation-preview","aria-label":"Formelvorschau"});let active=a;for(const field of [a,b,c])field.addEventListener("focus",()=>active=field);
 const text=v=>document.createTextNode(v),sup=v=>e("sup",{},v),sub=v=>e("sub",{},v);
 function make(){const x=a.value,y=b.value,z=c.value;switch(kind.value){case"fraction":return e("span",{},text("("),text(x),text(") / ("),text(y),text(")"));case"power":return e("span",{},text(x),sup(y));case"index":return e("span",{},text(x),sub(y));case"root":return e("span",{},y?sup(y):null,text("√("),text(x),text(")"));case"sum":return e("span",{},text("∑"),sub(y),sup(z),text(" "),text(x));default:return e("span",{},text(x))}}
 function label(el,name){el.firstChild.textContent=name}function update(){const labels={text:["Ausdruck","",""],fraction:["Zähler","Nenner",""],power:["Basis","Exponent",""],index:["Symbol","Index",""],root:["Radikand","Wurzelgrad (optional)",""],sum:["Summand","Untere Grenze","Obere Grenze"]}[kind.value];label(la,labels[0]);label(lb,labels[1]);label(lc,labels[2]);lb.hidden=!labels[1];lc.hidden=!labels[2];preview.replaceChildren(make())}
 for(const field of [kind,a,b,c])field.addEventListener("input",update);update();r.show("Formel einfügen",e("form",{class:"writer-bands-form",onsubmit:ev=>{ev.preventDefault();if(!a.value.trim()||["fraction","power","index","sum"].includes(kind.value)&&!b.value.trim()||kind.value==="sum"&&!c.value.trim()){r.notice("Bitte die erforderlichen Ausdrücke eingeben.");return}const result=make();r.close();p("insertHTML",result.outerHTML,sel)}},e("label",{},"Typ",kind),la,lb,lc,e("div",{class:"alp-equation-symbols"},...["＋","−","×","÷","√","∑","∫","π","∞","≈","≤","≥","²","³","α","β","Δ","θ","λ","±","≠"].map(symbol=>e("button",{type:"button",onclick:()=>{const field=active.closest("label")?.hidden?a:active;const start=field.selectionStart??field.value.length;field.setRangeText(symbol,start,field.selectionEnd??start,"end");field.focus();update()}},symbol))),preview,e("small",{},"Bearbeitbare Textformeln mit Hoch- und Tiefstellungen; kein vollständiger Math- oder OMML-Editor."),e("button",{type:"submit",class:"primary"},"Einfügen")));
}
''' +s[end:]
s=s.replace('`0.1.49`','`0.1.50`').replace('"Version 0.1.49"','"Version 0.1.50"');js.write_text(s)
css.write_text(css.read_text()+'''
@media screen{
.suite-writer .work-title.alp-work-title{background:var(--surface);border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:3px 10px;gap:7px;min-height:32px;height:auto;box-shadow:none}
.suite-writer .alp-work-title img{width:24px;height:24px;border-radius:5px;flex-shrink:0}
.suite-writer .alp-work-title-text{display:flex;align-items:center;gap:8px;min-width:0;flex:1}
.suite-writer .alp-work-title-text small{font-size:11px;white-space:nowrap;line-height:1.2;color:var(--muted)}
.suite-writer .alp-work-title-text h1{font-size:14px;line-height:1.2;margin:0;font-weight:600;white-space:nowrap;text-overflow:ellipsis;overflow:hidden}
.suite-writer .alp-work-title-text h1:before{content:"";display:inline-block;width:1px;height:13px;background:var(--line);margin-right:8px;vertical-align:-2px}
.suite-writer .alp-work-title .alp-work-save{flex-shrink:0;margin-left:auto;background:transparent;color:var(--module);border:1px solid var(--line);border-radius:5px;font-weight:600;font-size:12px;padding:3px 9px;min-height:26px;line-height:1.2;box-shadow:none}
.suite-writer .alp-work-title .alp-work-save:hover{background:color-mix(in srgb,var(--module) 10%,var(--surface))}
@media(max-width:600px){.suite-writer .alp-work-title-text small{display:none}.suite-writer .alp-work-title-text h1:before{display:none}}
}
.alp-equation-preview{min-height:48px;padding:10px;border:1px solid var(--line);border-radius:5px;display:grid;place-items:center;font-size:21px;font-family:Cambria,Georgia,serif;overflow-wrap:anywhere}
''')
(assets/'odt-0150.js').write_text(Path(__file__).with_name('odt-0150.js').read_text())
renames={p.name:p.name.replace('-0149.','-0150.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
data=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0150-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],sw.read_text())
match=re.search(r"const files = (\[.*?\]);",data);files=json.loads(match.group(1));files.append('assets/odt-0150.js');data=data[:match.start(1)]+json.dumps(files)+data[match.end(1):];sw.write_text(data)
