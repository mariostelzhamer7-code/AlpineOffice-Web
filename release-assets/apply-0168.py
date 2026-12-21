import sys,re,hashlib
from pathlib import Path
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0167.js'));css=next(assets.glob('index-*-0167.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
def rep(a,b):
 global s
 assert a in s,a[:150]
 s=s.replace(a,b,1)
# List paragraphs must not also format the invalid wrapping paragraph produced by execCommand.
rep('&&![...e.children].some(e=>F.test(e.tagName)&&t.intersectsNode(e)))}function we', '&&![...e.children].some(e=>F.test(e.tagName)&&t.intersectsNode(e))&&!(e.tagName!=="LI"&&[...e.querySelectorAll("li")].some(li=>t.intersectsNode(li))))}function we')
# Remove extra visual list indentation for explicitly specified paragraph indentation:
# the list marker remains outside the item and its text starts at the user's setting.
# Normalize browser-generated block wrappers after list command without changing list text.
rep(',i.dispatchEvent(new Event(`input`))}let m=new Set', ''';if(["insertUnorderedList","insertOrderedList"].includes(e)){for(const list of i.querySelectorAll("p>ul,p>ol")){const parent=list.parentElement;if([...parent.childNodes].every(node=>node===list||node.nodeType===3&&!node.textContent.trim()||node.nodeType===1&&node.matches("br"))){const wasSelected=r.rangeCount&&r.getRangeAt(0).intersectsNode(list);parent.replaceWith(list);if(wasSelected){const q=document.createRange();q.selectNodeContents(list);r.removeAllRanges();r.addRange(q)}}}}i.dispatchEvent(new Event(`input`))}let m=new Set''')
# Ctrl+Enter uses the same page break as the ribbon.
rep('i.addEventListener(`keydown`,e=>{(e.ctrlKey||e.metaKey)&&e.key.toLowerCase()===`f`&&(e.preventDefault(),Ae())});', '''i.addEventListener(`keydown`,e=>{if((e.ctrlKey||e.metaKey)&&e.key==="Enter"){e.preventDefault();p("insertHTML",'<hr data-page-break><p><br></p>');return}(e.ctrlKey||e.metaKey)&&e.key.toLowerCase()===`f`&&(e.preventDefault(),Ae())});''')
# Add widely available Unicode equivalents for Wingdings common symbols.
rep('Array.from("©®™€£¥§¶°±×÷≠≤≥µΩαβγπ√∞•→←↑↓✓★☆")','Array.from("©®™€£¥§¶°±×÷≠≤≥µΩαβγπ√∞•→←↑↓✓★☆☎✉☏✆☑☐☒☀☂❀♻❤⚠")')
# Offline, original vector-like clipart rendered as PNG for compatibility with DOCX.
clip=r'''function alpClipImage(kind){
 const canvas=document.createElement("canvas");canvas.width=480;canvas.height=480;const g=canvas.getContext("2d");g.scale(1.5,1.5);
 const ellipse=(x,y,rx,ry,angle,color)=>{g.fillStyle=color;g.beginPath();g.ellipse(x,y,rx,ry,angle,0,Math.PI*2);g.fill()};
 const path=(points,color)=>{g.fillStyle=color;g.beginPath();points.forEach(([x,y],j)=>j?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fill()};
 const rounded=(x,y,w,h,r,color)=>{g.fillStyle=color;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()};
 if(kind==="flower"){
  g.strokeStyle="#37834c";g.lineWidth=15;g.lineCap="round";g.beginPath();g.moveTo(160,139);g.quadraticCurveTo(150,225,164,293);g.stroke();
  ellipse(123,218,49,20,.62,"#65a950");ellipse(198,248,48,20,-.68,"#408f55");
  for(let n=0;n<8;n++){const a=n*Math.PI/4;ellipse(160+54*Math.cos(a),116+54*Math.sin(a),40,25,a,"#e76287")}
  ellipse(160,116,42,42,0,"#f4c656");ellipse(153,107,18,18,0,"#ffdc7f");
 }else if(kind==="tree"){
  rounded(145,162,28,133,8,"#886343");ellipse(160,102,79,79,0,"#73b985");ellipse(99,150,75,68,0,"#4d9661");ellipse(218,150,75,67,0,"#5da46b");ellipse(160,175,96,55,0,"#66ad70");
 }else if(kind==="mail"){
  rounded(28,78,264,165,18,"#dbe9f5");path([[28,99],[160,192],[292,99],[292,78],[28,78]],"#7da7cb");g.strokeStyle="#245687";g.lineWidth=6;g.beginPath();g.moveTo(34,99);g.lineTo(160,193);g.lineTo(286,99);g.stroke();
 }else if(kind==="mountains"){
  ellipse(237,69,34,34,0,"#eec260");path([[8,272],[112,85],[190,196],[242,112],[315,272]],"#507996");path([[112,85],[82,139],[112,128],[139,148]],"#f7fbff");path([[242,112],[219,150],[241,143],[263,154]],"#f7fbff");
 }
 return canvas.toDataURL("image/png");
}
function alpClipart(){
 const range=U(),items=[["flower","Blume"],["tree","Baum"],["mail","Briefumschlag"],["mountains","Berge"]];
 const cards=items.map(([id,label])=>{const src=alpClipImage(id);return e("button",{type:"button",class:"alp-clipart-card","aria-label":label,onclick:()=>{const image=e("img",{src,alt:label,style:"width:3cm;height:3cm"});r.close();p("insertHTML",image.outerHTML,range);s=[...i.querySelectorAll("img")].reverse().find(node=>node.src===src)||null;alpUpdateImageBox()}},e("img",{src,alt:""}),e("span",{},label))});
 r.show("ClipArt – lokale Grafiken",e("div",{class:"alp-clipart-grid"},...cards));
}
'''
rep('function alpSymbolChooser(){',clip+'function alpSymbolChooser(){')
rep('alpButton("Bild einfügen","▧",()=>{oe.value=``,oe.click()},"alp-large"),alpButton("Bild formatieren"', 'alpButton("Bild einfügen","▧",()=>{oe.value=``,oe.click()},"alp-large"),alpButton("ClipArt","◇",alpClipart),alpButton("Bild formatieren"')
# Add two native Writer templates, include title/subtitle placeholders.
rep(']],Sn=document.querySelector(`#app`)',' ],[`Newsletter`,`writer`,{html:`<h1>Newsletter</h1><p style="font-size:18pt;color:#245687">Untertitel</p><p>Einleitung und aktuelle Neuigkeiten</p><h2>Aktuelles</h2><p>Hier steht dein Text.</p>`}],[`Lebenslauf`,`writer`,{html:`<h1>Vorname Nachname</h1><p style="font-size:18pt;color:#245687">Berufsbezeichnung</p><p>Kontakt | Ort</p><h2>Berufserfahrung</h2><p>Zeitraum – Arbeitgeber – Tätigkeit</p><h2>Ausbildung</h2><p>Zeitraum – Ausbildung</p><h2>Kenntnisse</h2><p>Sprachen, IT und weitere Fähigkeiten</p>`}]],Sn=document.querySelector(`#app`)')
css.write_text(css.read_text()+'''
.paper :is(ul,ol):has(>li[style*="margin-left"]){padding-inline-start:0}
.alp-clipart-grid{display:grid;grid-template-columns:repeat(2,minmax(110px,1fr));gap:10px;padding:8px;max-width:560px}
.alp-clipart-card{display:flex;flex-direction:column;align-items:center;gap:6px;padding:10px;border:1px solid var(--border,#cbd5e1);border-radius:8px;background:var(--surface,#fff);cursor:pointer;color:var(--text,#172f47)}
.alp-clipart-card:hover,.alp-clipart-card:focus-visible{border-color:#1260a9;background:#e8f2fd;color:#12375c}
.alp-clipart-card img{width:90px;height:90px;object-fit:contain}
''')
s=s.replace('`0.1.67`','`0.1.68`').replace('"Version 0.1.67"','"Version 0.1.68"');js.write_text(s)
renames={p.name:p.name.replace('-0167.','-0168.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-garden-0168-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
