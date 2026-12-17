"""Fix Writer page proportions and add an independently toggled vertical ruler."""
from pathlib import Path
import re, json, hashlib, sys
root=Path(sys.argv[1]); assets=root/"assets"
js,=assets.glob("index-*-0125.js"); css,=assets.glob("index-*-0125.css")
html=root/"index.html"; sw=root/"sw.js"
s=js.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
rep('paper.style.setProperty("--alp-paper-height",height+"cm");','paper.style.setProperty("--alp-paper-height",height+"cm");paper.style.setProperty("--alp-paper-ratio",width+" / "+height);paper.dataset.orientation=data.orientation==="landscape"?"landscape":"portrait";')
rep('P.style.setProperty("--cm",100/width+"%");','''P.style.setProperty("--cm",100/width+"%");
  if(P.parentElement){
    P.parentElement.style.setProperty("--alp-paper-width",width+"cm");
    P.parentElement.style.setProperty("--alp-paper-ratio",width+" / "+alpPaperDims(data)[1]);
  }
  alpVerticalRuler(data,margins);''')
rep('});function he(){\n  const data=r.doc.data, width=alpPaperDims(data)[0];','''}),vertical=e("div",{class:"alp-vertical-ruler",hidden:r.doc.data.showVerticalRuler!==true,"aria-label":h("Vertikales Lineal in Zentimetern")});
function alpVerticalRuler(data,margins){
  const height=alpPaperDims(data)[1];
  vertical.style.setProperty("--alp-v-cm",100/height+"%");
  vertical.style.setProperty("--alp-v-top",margins.top/height*100+"%");
  vertical.style.setProperty("--alp-v-bottom",margins.bottom/height*100+"%");
  vertical.replaceChildren(...Array.from({length:Math.floor(height)+1},(_,n)=>e("span",{style:"top:"+n/height*100+"%"},String(n))));
}
function he(){
  const data=r.doc.data, width=alpPaperDims(data)[0];''')
rep('he();let _e=e(`div`,{class:`editor-stage writer-stage`},P,N,i,re,oe,A),I=', '''let alpPage=e("div",{class:"alp-page-sheet"},vertical,i),alpPageFrame=e("div",{class:"alp-page-frame"},P,N,alpPage,re);he();let _e=e(`div`,{class:`editor-stage writer-stage`},alpPageFrame,oe,A),I=''')
rep('function alpMargins(){','''function alpVerticalButton(){
  return alpToggle("Vertikales Lineal","↕",()=>!vertical.hidden,()=>{vertical.hidden=!vertical.hidden;M.showVerticalRuler=!vertical.hidden;document.querySelectorAll(".writer-toolbar button").forEach(button=>{if(button.getAttribute("aria-label")===h("Vertikales Lineal"))button.setAttribute("aria-pressed",String(!vertical.hidden))});r.change()});
}
function alpMargins(){''')
rep('C(`Anzeigen`,alpRulerButton())','C(`Anzeigen`,alpRulerButton(),alpVerticalButton())')
rep('C(`Anzeigen`,alpRulerButton(),alpToggle("Navigationsbereich"','C(`Anzeigen`,alpRulerButton(),alpVerticalButton(),alpToggle("Navigationsbereich"')
# All layout operations update the ruler, including margin presets and snapshot restoration.
rep('i.dataset.margin=k.includes(e.margin)?e.margin:`normal`,Nt(i,e),alpLayoutPaper(i,e);','i.dataset.margin=k.includes(e.margin)?e.margin:`normal`,Nt(i,e),alpLayoutPaper(i,e);')
rep('["Layout","Seitenränder, Papierformat und Spalten einstellen. Am Lineal die Randmarken ziehen."]','["Layout","Seitenränder, Papierformat und Spalten einstellen. Horizontales und vertikales Lineal getrennt einblenden. Am horizontalen Lineal die Randmarken ziehen."]')
s=s.replace('`0.1.25`','`0.1.26`').replace('"Version 0.1.25"','"Version 0.1.26"')
js.write_text(s)
overlay="""
@media screen {
 .writer-stage .alp-page-frame {width:min(calc(100% - 32px),var(--alp-paper-width,210mm));margin:0 auto;zoom:var(--alp-zoom,1)}
 .writer-stage[data-width="full"] .alp-page-frame {width:calc(100% - 32px)}
 .writer-stage .alp-page-sheet {position:relative;container-type:inline-size}
 .writer-stage .paper.alp-layout-paper {box-sizing:border-box;width:100%;max-width:none;min-height:0;aspect-ratio:var(--alp-paper-ratio,21 / 29.7);zoom:1;margin:0}
 .writer-stage .alp-page-frame .writer-ruler:not([hidden]) {box-sizing:border-box;width:100%;max-width:none;zoom:1}
 .writer-stage .alp-page-frame :is(.writer-page-header,.writer-page-footer) {width:100%}
 .alp-vertical-ruler:not([hidden]) {position:absolute;box-sizing:border-box;left:-30px;top:0;width:25px;height:100%;max-height:calc(100cqw / (var(--alp-paper-ratio,21 / 29.7)));border:1px solid #aebdca;background:linear-gradient(to bottom,#cdd6df 0 var(--alp-v-top),#fff var(--alp-v-top) calc(100% - var(--alp-v-bottom)),#cdd6df calc(100% - var(--alp-v-bottom)) 100%);color:#30465d;font-size:10px;overflow:hidden}
 .alp-vertical-ruler::before {content:"";position:absolute;inset:0 0 0 auto;width:6px;background:repeating-linear-gradient(to bottom,#526575 0 1px,transparent 1px calc(var(--alp-v-cm) / 2));pointer-events:none}
 .alp-vertical-ruler span {position:absolute;left:2px;line-height:1;font-variant-numeric:tabular-nums}
 .alp-vertical-ruler span:last-child {transform:translateY(-100%)}
 .print-preview-paper.alp-layout-paper {width:min(100%,var(--alp-paper-width,210mm));min-height:0;aspect-ratio:var(--alp-paper-ratio,21 / 29.7)}
}
@media print {
 .alp-page-frame,.alp-page-sheet {display:contents}
 .alp-vertical-ruler {display:none!important}
 .paper.alp-layout-paper {page:writer-custom!important}
}
"""
css.write_text(css.read_text()+"\n"+overlay)
renames={p.name:p.name.replace("-0125.","-0126.") for p in (js,css)}
for p in list(assets.glob("*.js"))+list(assets.glob("*.css"))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
data,count=re.subn(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-layout-0126-"+hashlib.sha256((s+overlay).encode()).hexdigest()[:10]+m[2],sw.read_text())
assert count==1;sw.write_text(data)
assert all((root/p).is_file() for p in json.loads(re.search(r"const files = (\[.*?\]);",data).group(1)))
print("AlpineOffice 0.1.26: landscape proportions, vertical ruler, offline cache verified.")
