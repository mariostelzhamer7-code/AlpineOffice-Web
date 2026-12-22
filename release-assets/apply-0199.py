import sys,re,hashlib,shutil,json
from pathlib import Path
root,src=map(Path,sys.argv[1:3]);assets=root/'assets'
js=next(assets.glob('index-*-0198.js'));css=next(assets.glob('index-*-0198.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text();assert s.count('yn=`0.1.98`')==1
s="import {reviewed as alpReviewedLanguages,flagCountry as alpFlagCountry} from './languages-0199.js';\n"+s
s=s.replace('yn=`0.1.98`','yn=`0.1.99`').replace('./alpinepdf-0198.js','./alpinepdf-0199.js')
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
replace('sv:`Svenska`},f=`de`;','sv:`Svenska`,uk:`Українська`},f=`de`;Object.assign(u.ro,alpReviewedLanguages.ro);u.uk={...u.en,...alpReviewedLanguages.uk};')
replace('Object.entries(d).map(([e,r])=>t(r,$(async()=>','Object.entries(d).map(([e,r])=>{const btn=t(r,$(async()=>')
replace('{lang:e,"aria-pressed":e===n?`true`:`false`})));Ln(h(`Sprache`),r,`language-dialog`)}','{lang:e,"aria-pressed":e===n?`true`:`false`});const flag=document.createElement("img");flag.className="alp-language-flag";flag.alt="";flag.setAttribute("aria-hidden","true");flag.src=new URL("./flags/"+alpFlagCountry[e]+".svg",import.meta.url).href;btn.prepend(flag);return btn}));Ln(h(`Sprache`),r,`language-dialog`)}')
notes=['Bearbeitbare Word-Rekonstruktion mit Schriftformaten, Tabellenbreiten und Seitenformaten','Excel-Export mit Zahlen, Beträgen, Datums- und Prozentformaten','PowerPoint-Rekonstruktion mit getrennten Text-, Bild- und Rechteckobjekten','Überarbeitete rumänische Oberfläche, Ukrainisch und runde Originalflaggen in der Sprachauswahl']
old=['Automatische PDF-Formularberechnungen mit verketteten Feldregeln','Zahlen-, Betrags-, Datums- und E-Mail-Validierung sowie bedingte Pflichtfelder','Lokaler JSON-Import und JSON-/CSV-Export von Formulardaten','Formularregeln bleiben in der PDF-Datei gespeichert; keine eingebetteten Skripte']
for a,b in zip(old,notes):s=s.replace(a,b)
js.write_text(s)
css.write_text(css.read_text()+'\n.language-list button{display:flex;align-items:center;gap:12px;text-align:left;justify-content:flex-start}.alp-language-flag{width:26px;height:26px;flex:0 0 26px;object-fit:cover;border-radius:50%;box-shadow:0 0 0 1px #172f5525}\n')
names=['alpinepdf-0199.js','pdf-convert-0199.js','languages-0199.js']
for n in names:shutil.copyfile(src/n,assets/n)
extra=['assets/'+n for n in names]
if len(sys.argv)>3:
 dep=Path(sys.argv[3])/'flag-icons'; flags=assets/'flags';flags.mkdir(exist_ok=True)
 countries='de bg cz dk gr gb es ee fi fr ie hr hu it lt lv mt nl pl pt ro sk si se ua'.split()
 for country in countries:
  f=dep/'flags/1x1'/f'{country}.svg';assert f.is_file(),f
  shutil.copyfile(f,flags/f.name);extra.append('assets/flags/'+f.name)
 for p in dep.glob('LICENSE*'):
  if p.is_file():shutil.copyfile(p,flags/'LICENSE.txt');extra.append('assets/flags/LICENSE.txt');break
renames={p.name:p.name.replace('-0198.','-0199.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
(root/'version.json').write_text(json.dumps({'version':'0.1.99','date':'2026-12-22','notes':notes},ensure_ascii=False))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"pdf-conversion-0199-"+hashlib.sha256(''.join((src/n).read_text() for n in names).encode()).hexdigest()[:10]+m[2],v)
m=re.search(r'const files = (\[.*?\]);',v);files=json.loads(m[1]);files=sorted(set(files+extra));v=v[:m.start(1)]+json.dumps(files)+v[m.end(1):];sw.write_text(v)
for f in files:assert (root/f).is_file(),f
print('0.1.99: editable Office export, language improvements and locally bundled flags')
