import sys,re,hashlib,shutil,json
from pathlib import Path
root,source=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0188.js'));css=next(assets.glob('index-*-0188.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.1.88`')==1
s=s.replace('yn=`0.1.88`','yn=`0.1.89`').replace('./alpinepdf-0188.js','./alpinepdf-0189.js')
filepage=r"""function alpPdfFilePage(){
 const api=d.pdfFile,info=api.info(),present=api.hasFile();
 const action=(label,icon,detail,fn,disabled=false)=>{const button=t(h(label),$(fn),{class:"alp-file-action","aria-label":h(label),disabled});button.replaceChildren(e("span",{class:"alp-file-icon","aria-hidden":"true"},icon),e("span",{class:"alp-file-text"},e("strong",{},h(label)),e("small",{},detail)));return button};
 const card=(title,...items)=>e("section",{class:"alp-file-card"},e("h3",{},h(title)),...items);
 return e("div",{class:"alp-file-page"},
 e("div",{class:"alp-file-heading"},t(h("Zurück zum Dokument"),()=>A("Start"),{class:"alp-file-back"}),e("h2",{},h("Datei"))),
 e("div",{class:"alp-file-grid"},e("div",{class:"alp-file-left"},
 card("Datei",action("Neues PDF","＋","Leere PDF-Datei erstellen",()=>{A("Start");return api.createBlank()}),action("Öffnen","↗","PDF von diesem Gerät öffnen",api.open),action("Speichern","↓","Lokalen AlpineOffice-Entwurf sichern",()=>or(n)),action("Speichern unter","⇩","AlpineOffice-Dateikopie speichern",()=>ar(n)),action("Umbenennen","✎","Dokumenttitel ändern",()=>sr(n)),action("Dokumenteigenschaften","ⓘ","Titel, Autor und Dateiinformationen",api.metadata,!present),action("Dokument schließen","×","Dokument schließen",()=>qn(n.id))),
 card("Exportieren",action("PDF-Datei (.pdf)","▤","Bearbeitete PDF-Datei herunterladen",api.download,!present),action("Druckansicht öffnen","▤","PDF in der Druckansicht öffnen",api.openNative,!present),action("Text als TXT","T","Text aus allen Seiten exportieren",api.textExport,!present),action("Seite als PNG","▧","Aktuelle Seite als Bild speichern",()=>api.imageExport("image/png"),!present),action("Seite als JPG","▧","Aktuelle Seite als JPEG speichern",()=>api.imageExport("image/jpeg"),!present))),
 e("aside",{class:"alp-file-info"},zn("pdf"),e("h2",{},n.title),e("p",{},"AlpinePDF-Dokument"),e("dl",{},e("dt",{},"Seiten"),e("dd",{},String(info.pages||0)),e("dt",{},"Dateigröße"),e("dd",{},info.size),e("dt",{},"Speicherort"),e("dd",{},"Lokal auf diesem Gerät")))));
}
"""
assert s.count('function alpCompactInsert(){')==1
s=s.replace('function alpCompactInsert(){',filepage+'function alpCompactInsert(){')
old='y&&(o.dataset.writerTab=e),o.replaceChildren(...(y&&e==="Datei"?[alpFilePage()]:y?b(n):n))'
new='y&&(o.dataset.writerTab=e),o.classList.toggle("alp-pdf-file-toolbar",!!d.pdfFile&&e==="Datei"),o.replaceChildren(...(d.pdfFile&&e==="Datei"?[alpPdfFilePage()]:y&&e==="Datei"?[alpFilePage()]:y?b(n):n))'
assert s.count(old)==1
s=s.replace(old,new)
old='()=>{E=!0,A(e)},{"aria-pressed":s===e?'
new='()=>{E=!0;if(d.pdfFile){d.pdfFile.beforeTab().then(ok=>{if(ok)A(e)}).catch(Z)}else A(e)},{"aria-pressed":s===e?'
assert s.count(old)==1
s=s.replace(old,new);js.write_text(s)
shutil.copyfile(source/'alpinepdf-0189.js',assets/'alpinepdf-0189.js')
rules="""
.alp-pdf-edit-layer{position:absolute;inset:0;z-index:5;pointer-events:none;overflow:hidden}
.alp-pdf-edit-layer[hidden]{display:none}
.alp-pdf-edit-target{position:absolute!important;pointer-events:auto;display:block!important;min-width:0!important;min-height:0!important;padding:0!important;margin:0!important;border:1px solid #c12640!important;border-radius:2px!important;background:rgba(193,38,64,.04)!important;cursor:text!important;box-shadow:none!important}
.alp-pdf-edit-target:hover,.alp-pdf-edit-target:focus-visible{background:rgba(193,38,64,.14)!important;outline:1px solid #c12640}
.alp-pdf-inline-editor{position:absolute!important;z-index:1;pointer-events:auto;display:block!important;min-width:0!important;min-height:0!important;max-width:none!important;max-height:none!important;margin:0!important;padding:0!important;border:1px solid #b72c42!important;outline:1px solid #b72c42!important;border-radius:1px!important;box-sizing:border-box!important;resize:none!important;background:#fff!important;white-space:pre;overflow:auto;letter-spacing:normal}
.alp-pdf-inline-measure{position:absolute;left:-10000px;top:0;white-space:pre;visibility:hidden}
.alp-pdf-workspace .alp-pdf-edit-primary{background:#fbe9ed;border:1px solid #e8bec8!important;color:#90223a!important;font-weight:650}
.alp-pdf-workspace .alp-pdf-edit-primary[aria-pressed=true]{background:#f3cbd3!important;border-color:#b72c42!important}
.alp-pdf-workspace>.toolbar.alp-pdf-file-toolbar{display:block;flex:1;min-height:0;overflow:auto;background:var(--stage);padding:0}
.alp-pdf-workspace:has(>.alp-pdf-file-toolbar)>:is(.work-body,.statusbar){display:none}
.alp-pdf-file-toolbar .alp-file-icon{color:#b72c42;background:#fbe9ed}
"""
css.write_text(css.read_text()+'\n'+rules)
renames={p.name:p.name.replace('-0188.','-0189.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files=[f for f in files if f != 'assets/alpinepdf-0188.js']+['assets/alpinepdf-0189.js'];v=v[:m.start(1)]+json.dumps(sorted(set(files)))+v[m.end(1):];v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pdf-inline-0189-"+hashlib.sha256((s+(source/'alpinepdf-0189.js').read_text()+(source/'pdf-edit-0188.js').read_text()).encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.1.89 AlpinePDF direct editing and file page')
