import sys,re,hashlib,json,shutil
from pathlib import Path
root=Path(sys.argv[1]); source=Path(sys.argv[2]); package=Path(sys.argv[3])
assets=root/'assets';js=next(assets.glob('index-*-0184.js'));css=next(assets.glob('index-*-0184.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
assert json.loads((package/'package.json').read_text())['version']=='5.6.205'
def replace(old,new):
 global s
 assert s.count(old)==1,old[:200]
 s=s.replace(old,new,1)
a=s.index('fn={initial:()=>({pdf:');b=s.index('},pn={',a)+1
s=s[:a]+'''fn={initial:()=>({pdf:""}),valid:e=>typeof e.pdf==="string"&&/^(?:[\\w+/]{4})*(?:[\\w+/]{2}==|[\\w+/]{3}=)?$/.test(e.pdf),render(ctx){return renderAlpinePDF(ctx,{lib:dn,encode:o,decode:s,download:n})}}'''+s[b:]
s='import {renderAlpinePDF} from "./alpinepdf-0185.js";\nasync function alpOpenPdfBytes(bytes,title){if(bytes.length>25*1024*1024)throw Error("PDF überschreitet 25 MB.");await (await dn()).PDFDocument.load(bytes);await Q("pdf",String(title||"PDF-Dokument").slice(0,200),{pdf:o(bytes)})}\n'+s
replace('openPrint:g,keepURL:', '''openPrint:g,openPdf:()=>Jn(".pdf,application/pdf",Xn),newPdf:async()=>{const lib=await dn(),doc=await lib.PDFDocument.create();doc.addPage(lib.PageSizes.A4);await alpOpenPdfBytes(await doc.save(),"PDF-Dokument")},importPdf:alpOpenPdfBytes,recents:n.kind==="pdf"?[...q.values()].filter(item=>item.kind==="pdf"&&item.data.pdf).sort((a,b)=>b.updated-a.updated).map(({id,title})=>({id,title})):[],openRecent:id=>Gn(id),keepURL:''')
replace('class:`workspace`,style:`--module:`+i','class:n.kind==="pdf"?"workspace alp-pdf-workspace":`workspace`,style:`--module:`+i')
replace('q.get(Y)?.kind===`writer`?`suite suite-writer`:`suite`','q.get(Y)?.kind===`writer`?`suite suite-writer`:q.get(Y)?.kind==="pdf"?"suite suite-pdf":`suite`')
replace('yn=`0.1.84`','yn=`0.1.85`')
js.write_text(s);css.write_text(css.read_text()+'\n'+(source/'alpinepdf-0185.css').read_text())
shutil.copyfile(source/'alpinepdf-0185.js',assets/'alpinepdf-0185.js')
p=assets/'pdfjs';p.mkdir(exist_ok=True)
for f in ['pdf.min.mjs','pdf.worker.min.mjs']:shutil.copyfile(package/'legacy'/'build'/f,p/f)
for folder in ['cmaps','standard_fonts','wasm','iccs']:shutil.copytree(package/folder,p/folder,dirs_exist_ok=True)
shutil.copyfile(package/'LICENSE',p/'LICENSE.txt')
renames={js.name:js.name.replace('-0184.','-0185.'),css.name:css.name.replace('-0184.','-0185.')}
for f in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=f.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:f.write_text(new)
for f in [js,css]:f.rename(f.with_name(renames[f.name]))
v=sw.read_text()
match=re.search(r'const files = (\[.*?\]);',v)
files=json.loads(match[1]);files+=['assets/alpinepdf-0185.js']+[str(f.relative_to(root)) for f in p.rglob('*') if f.is_file()]
v=v[:match.start(1)]+json.dumps(sorted(set(files)))+v[match.end(1):]
v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pdf-0185-"+hashlib.sha256((s+(source/'alpinepdf-0185.js').read_text()).encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print("AlpinePDF 0.1.85: local PDF.js assets and offline cache",len(files))
