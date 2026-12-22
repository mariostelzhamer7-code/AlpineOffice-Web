import sys,re,hashlib,shutil,json
from pathlib import Path
root,source=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0189.js'));css=next(assets.glob('index-*-0189.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.1.89`')==1
s=s.replace('yn=`0.1.89`','yn=`0.1.90`').replace('./alpinepdf-0189.js','./alpinepdf-0190.js')
def replace(old,new):
 global s
 assert s.count(old)==1,(old,s.count(old))
 s=s.replace(old,new)
replace('async function alpPdfLetters(letters,fileName){','async function alpPdfLetters(letters,fileName,returnBytes=false){')
replace('n(fileName+".pdf",await pdf.save(),"application/pdf");','const result=await pdf.save();if(returnBytes)return result;n(fileName+".pdf",result,"application/pdf");')
replace('async function alpSavePDF(){', '''async function alpMobileWriterPrint(){
 try{r.notice("Druck-PDF wird vorbereitet …");const bytes=await alpPdfLetters(alpPDFSections(M,G(i.innerHTML)),r.name,true),file=new File([bytes],r.name+".pdf",{type:"application/pdf"});
 const share=async()=>{try{if(navigator.share&&(!navigator.canShare||navigator.canShare({files:[file]}))){await navigator.share({files:[file]})}else n(file.name,bytes,"application/pdf")}catch(err){if(err.name!=="AbortError")r.notice(err.message)}};
 r.show("Drucken auf iPhone / iPad",e("div",{class:"alp-pdf-form"},e("p",{},"Tippe auf Teilen / Drucken und wähle im iOS-Menü Drucken. Alternativ die PDF in Dateien speichern und dort drucken."),t("Teilen / Drucken",share,{class:"primary"}),t("PDF herunterladen",()=>n(file.name,bytes,"application/pdf")),t("PDF im Browser öffnen",()=>{const url=URL.createObjectURL(file),a=e("a",{href:url,target:"_blank",rel:"noopener"});document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),120000)})),"alp-mobile-print");
 }catch(err){r.notice(err.message)}
}
async function alpSavePDF(){''')
replace('beforePrint:alpPreparePrint,printPreview:Gt','beforePrint:alpPreparePrint,mobilePrint:alpMobileWriterPrint,printPreview:Gt')
apple='(/iPad|iPhone|iPod/.test(navigator.userAgent)||(navigator.platform==="MacIntel"&&navigator.maxTouchPoints>1))'
replace('if(n.kind==="writer"){K.close();p();return}',f'if(n.kind==="writer"){{K.close();if({apple}&&d.mobilePrint){{d.mobilePrint();return}}p();return}}')
# Writer print toolbar may call print directly bypassing g; inspect bindings in QA.
js.write_text(s)
for name in ['alpinepdf-0190.js','pdf-edit-0190.js','pdf-tools-0190.js']:shutil.copyfile(source/name,assets/name)
# Pinned dependencies delivered with web app, never fetched from third-party origins at runtime.
dep=Path(sys.argv[3]) if len(sys.argv)>3 else None
extra=[]
if dep:
 dest=assets/'pdf-tools';(dest/'core').mkdir(parents=True,exist_ok=True);(dest/'lang').mkdir(exist_ok=True)
 def copy(src,dst):
  assert src.is_file(),src
  shutil.copyfile(src,dst);extra.append(str(dst.relative_to(root)))
 for name in ['tesseract.min.js','worker.min.js']:copy(dep/'tesseract.js/dist'/name,dest/name)
 for p in (dep/'tesseract.js-core').glob('tesseract-core*.wasm*'):copy(p,dest/'core'/p.name)
 assert (dest/'core/tesseract-core-lstm.wasm.js').is_file()
 for lang in ['deu','eng']:copy(dep/f'@tesseract.js-data/{lang}/4.0.0_best_int/{lang}.traineddata.gz',dest/'lang'/f'{lang}.traineddata.gz')
 copy(dep/'pptxgenjs/dist/pptxgen.bundle.js',dest/'pptxgen.bundle.js')
 for package in ['tesseract.js','tesseract.js-core','pptxgenjs','@tesseract.js-data/deu','@tesseract.js-data/eng']:
  base=dep/package
  for p in base.glob('LICENSE*'):
   if p.is_file():copy(p,dest/(package.replace('/','-').replace('@','')+'-license'+p.suffix+'.txt'))
rules="""
.alp-pdf-redact-mask{position:absolute;background:#000;opacity:.8;border:1px dashed #fff;pointer-events:none}
.alp-pdf-image-target{position:absolute;pointer-events:auto;border:2px solid #b72c42;background:#b72c4210;cursor:move;touch-action:none;box-sizing:border-box}
.alp-pdf-image-handle{position:absolute;bottom:-6px;right:-6px;min-width:0!important;min-height:0!important;width:14px;height:14px;padding:0!important;border:1px solid #fff;background:#b72c42!important;cursor:nwse-resize;touch-action:none}
.alp-pdf-sign-pad{width:100%;height:auto;border:1px solid #98a9bb;border-radius:8px;touch-action:none;background:#fff}
.alp-pdf-comment{display:grid;gap:6px;border:1px solid var(--line);border-radius:8px;padding:10px}
.alp-pdf-comment-actions{display:flex;flex-wrap:wrap;gap:4px}
.alp-pdf-compare{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.alp-pdf-compare pre{min-width:0;white-space:pre-wrap;overflow-wrap:anywhere;max-height:300px;overflow:auto;background:var(--surface);padding:8px;border:1px solid var(--line)}
.alp-pdf-workspace .alp-pdf-toolrow{align-items:stretch}
.alp-pdf-workspace .alp-pdf-toolgroup{min-width:max-content;flex:1 0 auto}
.alp-pdf-workspace .alp-pdf-tool{font-size:.77rem;white-space:normal;line-height:1.15;max-width:100px}
@media(max-width:720px){.alp-pdf-workspace .alp-pdf-tool{min-height:48px;min-width:64px}.alp-pdf-compare{grid-template-columns:1fr}}
"""
css.write_text(css.read_text()+'\n'+rules)
renames={p.name:p.name.replace('-0189.','-0190.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files=[f for f in files if f not in ('assets/alpinepdf-0189.js','assets/pdf-edit-0188.js')]+['assets/alpinepdf-0190.js','assets/pdf-edit-0190.js','assets/pdf-tools-0190.js']+extra;v=v[:m.start(1)]+json.dumps(sorted(set(files)))+v[m.end(1):];v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pdf-tools-0190-"+hashlib.sha256((s+(source/'alpinepdf-0190.js').read_text()+(source/'pdf-edit-0190.js').read_text()+(source/'pdf-tools-0190.js').read_text()).encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.1.90 PDF tools and mobile print')
