import sys,re,hashlib,shutil,json
from pathlib import Path
root,source=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0190.js'));css=next(assets.glob('index-*-0190.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,(old,s.count(old))
 s=s.replace(old,new)
replace('yn=`0.1.90`','yn=`0.1.91`')
replace('./alpinepdf-0190.js','./alpinepdf-0191.js')
replace('let e=new Uint8Array(await t.arrayBuffer());return await(await dn()).PDFDocument.load(e),Q(`pdf`,n,{pdf:o(e)})','let e=await alpPreparePdfImport(new Uint8Array(await t.arrayBuffer()));if(e)return Q(`pdf`,n,{pdf:o(e)})')
replace('await (await dn()).PDFDocument.load(bytes);','bytes=await alpPreparePdfImport(bytes);if(!bytes)return;')
replace('async function Xn(t){','''async function alpPreparePdfImport(bytes){
 try{await(await dn()).PDFDocument.load(bytes);return bytes}catch(err){if(!/encrypt/i.test(err?.message||"")&&!/EncryptedPDF/.test(err?.name||""))throw err}
 const {qpdf}=await import("./pdf-security-0191.js");
 return new Promise(resolve=>{
  let settled=false,working=false;
  const password=e("input",{type:"password","aria-label":"PDF-Öffnungspasswort",autocomplete:"off"});
  const msg=e("p",{role:"status"},"Passwort der PDF-Datei eingeben.");
  const submit=e("button",{type:"submit",class:"primary"},"PDF lokal entsperren");
  const finish=value=>{if(settled)return;settled=true;K.removeEventListener("close",onClose);resolve(value)};
  const onClose=()=>{if(!K.open)finish(null)};
  Ln("Passwortgeschützte PDF öffnen",e("form",{class:"alp-pdf-form",onsubmit:async ev=>{ev.preventDefault();if(working)return;working=true;submit.disabled=true;const secret=password.value;password.value="";try{const result=await qpdf("decrypt",bytes,{password:secret});if(result.bytes.length>25*1024*1024)throw Error("PDF überschreitet 25 MB.");await(await dn()).PDFDocument.load(result.bytes);if(settled)return;finish(result.bytes);K.close()}catch(err){if(!settled){msg.textContent=err.message;submit.disabled=false;working=false;password.focus()}}}},e("p",{},"Nur bei Berechtigung öffnen. Die Bearbeitung erzeugt einen UNVERSCHLÜSSELTEN lokalen Entwurf. Die geschützte Quelldatei bleibt unverändert."),e("label",{},"Passwort",password),msg,submit,t("Abbrechen",()=>K.close())));
  K.addEventListener("close",onClose);password.focus()
 })
}
async function Xn(t){''')
js.write_text(s)
names=['alpinepdf-0191.js','pdf-tools-0191.js','pdf-security-0191.js','pdf-qpdf-0191-worker.js']
for name in names:shutil.copyfile(source/name,assets/name)
extra=['assets/'+n for n in names]
if len(sys.argv)>3:
 dep=Path(sys.argv[3]);dest=assets/'pdf-tools';q=dest/'qpdf';q.mkdir(parents=True,exist_ok=True)
 def copy(src,dst):
  assert src.is_file(),src
  dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);extra.append(str(dst.relative_to(root)))
 qsrc=dep/'@arshad-shah/qpdf-wasm/dist'
 for p in qsrc.rglob('*'):
  if p.is_file() and p.suffix in ('.js','.mjs','.wasm','.json'):copy(p,q/p.relative_to(qsrc))
 assert (q/'index.js').is_file(),list(q.iterdir())
 assert (q/'qpdf.wasm').is_file()
 copy(dep.parent/'pdf-sign-0191-worker.js',dest/'pdf-sign-0191-worker.js')
 for package in ['@arshad-shah/qpdf-wasm','@signpdf/signpdf','@signpdf/signer-p12','@signpdf/utils','@signpdf/placeholder-pdf-lib','node-forge','buffer','pdf-lib']:
  for p in (dep/package).glob('LICENSE*'):
   if p.is_file():copy(p,dest/(package.replace('/','-').replace('@','')+'-license'+p.suffix+'.txt'))
renames={p.name:p.name.replace('-0190.','-0191.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files=[f for f in files if f not in ('assets/alpinepdf-0190.js','assets/pdf-tools-0190.js')]+extra
v=v[:m.start(1)]+json.dumps(sorted(set(files)))+v[m.end(1):];v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pdf-security-0191-"+hashlib.sha256((s+''.join((source/n).read_text() for n in names)).encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.1.91 PDF security and layout tools')
