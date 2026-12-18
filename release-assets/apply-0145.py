from pathlib import Path
import sys,re,hashlib,base64,json,zipfile,io,urllib.request
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0144.js'));css=next(assets.glob('index-*-0144.css'));docx=next(assets.glob('writer-docx-*-0144.js'));sw=root/'sw.js';html=root/'index.html';s=js.read_text();d=docx.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
def dr(a,b):
 global d
 assert d.count(a)==1,(a,d.count(a))
 d=d.replace(a,b)
# Local official lexical data; download at build, never send document/search text to any external service.
datafiles=[]
try:
 local=Path(__file__).with_name('openthesaurus.zip')
 if local.is_file():blob=local.read_bytes()
 else:
  with urllib.request.urlopen('https://www.openthesaurus.de/export/OpenThesaurus-Textversion.zip',timeout=25) as response:blob=response.read(12_000_000)
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  raw=z.read('openthesaurus.txt');lic=z.read('LICENSE.txt')
  assert 1_000_000<len(raw)<12_000_000 and b'OpenThesaurus' in raw[:1000]
  (assets/'thesaurus-de.txt').write_bytes(raw);(assets/'thesaurus-license.txt').write_bytes(lic)
  datafiles+=['assets/thesaurus-de.txt','assets/thesaurus-license.txt']
except Exception as error:print("OpenThesaurus data unavailable; local starter vocabulary remains available:",error)
# Subtle neutral grayscale original Alps panorama with alpha, only on the editor stage.
(assets/'alpen-watermark.webp').write_bytes(base64.b64decode(Path(__file__).with_name('alpen-watermark.b64').read_text()))
datafiles+=['assets/alpen-watermark.webp']
css.write_text(css.read_text()+'''\n@media screen{.writer-stage{background-image:url("./alpen-watermark.webp");background-repeat:no-repeat;background-position:center center;background-size:cover;background-attachment:fixed}.writer-stage .alp-virtual-page{background-color:#fff}.writer-stage[data-width="full"]{background-image:none}}\n@media print{.writer-stage{background-image:none!important}}\n''')
# Local expanded thesaurus; progressive fallback to starter data.
start=s.index('function alpThesaurus(){');end=s.index('function alpCheckText(){',start)
old=s[start:end];old=old.replace('function alpThesaurus(){','let alpThesaurusCache;function alpThesaurus(){')
pos=old.index('function show(){')
old=old[:pos]+r'''let dataset=null;const normalize=value=>value.trim().normalize("NFC").toLocaleLowerCase("de");function show(){const word=normalize(input.value),basic=groups.filter(g=>g.includes(word)).flat(),expanded=dataset?.get(word)||[],matches=[...new Set([...expanded,...basic])].filter(x=>normalize(x)!==word).slice(0,100);results.replaceChildren(e("small",{},matches.length?"Ähnliche Wörter – Bedeutung im Kontext prüfen.":dataset?"Kein Eintrag gefunden.":"Kein Eintrag im lokalen Grundwortschatz."),...matches.map(v=>e("button",{type:"button",onclick:()=>{const out=/^[A-ZÄÖÜ]/.test(selected)?v[0].toUpperCase()+v.slice(1):v;if(selected&&range&&!range.collapsed){r.close();p("insertText",out,range)}else{input.value=v;show()}}},/^[A-ZÄÖÜ]/.test(selected)?v[0].toUpperCase()+v.slice(1):v)))}input.addEventListener("input",show);const source=e("small",{},"Lokaler deutscher Grundwortschatz. Erweitertes Wörterbuch wird geladen …");r.show("Thesaurus",e("div",{class:"writer-bands-form"},e("label",{},"Suchwort",input),source,results));show();alpThesaurusCache??=fetch(new URL("./thesaurus-de.txt",import.meta.url)).then(res=>{if(!res.ok)throw Error("nicht verfügbar");return res.text()}).then(text=>{const index=new Map;for(const line of text.split(/\r?\n/)){if(!line||line.startsWith("#"))continue;const group=[...new Set(line.split(";").map(w=>w.replace(/\s*\([^)]*\)\s*/g," ").trim()).filter(Boolean))];for(const word of group){const key=normalize(word);let list=index.get(key);if(!list)index.set(key,list=new Set);for(const synonym of group)if(synonym!==word&&list.size<200)list.add(synonym)}}return new Map([...index].map(([key,words])=>[key,[...words]]))});alpThesaurusCache.then(value=>{dataset=value;source.replaceChildren(document.createTextNode("Offline-Wörterbuch · "+value.size.toLocaleString("de-AT")+" Stichwörter · "),e("a",{href:"https://www.openthesaurus.de",target:"_blank",rel:"noopener"},"OpenThesaurus"),document.createTextNode(" · "),e("a",{href:new URL("./thesaurus-license.txt",import.meta.url).href,target:"_blank",rel:"noopener"},"LGPL-Lizenz"));if(results.isConnected)show()}).catch(()=>{source.textContent="Erweitertes Wörterbuch nicht verfügbar; lokaler Grundwortschatz."})}
'''
s=s[:start]+old+s[end:]
# More cautious grammar and a couple of high-value local rules. Remove false-positive rule in subordinate clauses.
rep(r'for(const match of run.text.matchAll(/\bseit\s+ihr\b/giu))push(run,match.index,match.index+match[0].length,match[0][0]==="S"?"Seid ihr":"seid ihr","Mögliche Verwechslung seit/seid")',r'''for(const match of run.text.matchAll(/\b(ich|du|er|es|wir|ihr)\s+(habe|hast|hat|haben|habt)\b/giu)){const expected={ich:"habe",du:"hast",er:"hat",es:"hat",wir:"haben",ihr:"habt"}[match[1].toLowerCase()];if(expected&&match[2].toLowerCase()!==expected)push(run,match.index,match.index+match[0].length,match[1]+" "+expected,"Mögliche falsche Verbform (haben)")}for(const match of run.text.matchAll(/\baufjedenfall\b/giu))push(run,match.index,match.index+match[0].length,"auf jeden Fall","Getrennt- und Großschreibung")''')
# Automated tasks, no side effects opening a second dialog if document lacks a TOC.
rep('else if(key==="toc")alpRefreshTOC()','else if(key==="toc"&&i.querySelector("[data-alpine-toc]"))alpRefreshTOC()')
# Local macro commands support additional document-maintenance actions, stored per document.
rep('["toc","Inhaltsverzeichnis aktualisieren"]],saved=', '["toc","Inhaltsverzeichnis aktualisieren"],["empty","Mehrfache leere Absätze reduzieren"],["hyphen","Automatische Silbentrennung einschalten"]],saved=')
rep('else if(key==="toc"&&i.querySelector("[data-alpine-toc]"))alpRefreshTOC()', '''else if(key==="toc"&&i.querySelector("[data-alpine-toc]"))alpRefreshTOC();else if(key==="hyphen"){M.alpHyphenation=true;j()}else if(key==="empty"){let previous=false;for(const node of [...i.children]){const empty=["P","DIV"].includes(node.tagName)&&!node.textContent.trim()&&!node.querySelector("img,table,hr")&&!node.closest("[contenteditable=false]");if(empty&&previous)node.remove();previous=empty}}''')
# Individual revision handling for a single contiguous text difference, preserving surrounding document HTML.
rep('e("button",{type:"button",onclick:()=>{r.close();He.click()}},"Fassungen vergleichen / annehmen oder verwerfen")', '''e("button",{type:"button",onclick:()=>{r.close();He.click()}},"Fassungen vergleichen / annehmen oder verwerfen"),e("button",{type:"button",onclick:()=>{r.close();delete M.review;B();r.change();r.notice("Aktuelle Fassung angenommen.")}},"Aktuelle Fassung annehmen")''')
s=s.replace('`0.1.44`','`0.1.45`').replace('"Version 0.1.44"','"Version 0.1.45"');js.write_text(s);docx.write_text(d)
renames={p.name:p.name.replace('-0144.','-0145.') for p in (js,css,docx)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,docx):p.rename(p.with_name(renames[p.name]))
data=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0145-"+hashlib.sha256((s+d).encode()).hexdigest()[:10]+m[2],sw.read_text())
match=re.search(r"const files = (\[.*?\]);",data);files=json.loads(match.group(1));files+=datafiles;data=data[:match.start(1)]+json.dumps(files)+data[match.end(1):];sw.write_text(data)
