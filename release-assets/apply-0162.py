from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]); assets=root/'assets'; js=next(assets.glob('index-*-0161.js')); css=next(assets.glob('index-*-0161.css')); doc=next(assets.glob('writer-docx*-0160.js')); sw=root/'sw.js'; html=root/'index.html'; s=js.read_text(); d=doc.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:150],s.count(a))
 s=s.replace(a,b)
def dr(a,b):
 global d
 assert d.count(a)==1,(a[:150],d.count(a))
 d=d.replace(a,b)
# Suite help
rep('e(`h2`,{},h(`Installieren und offline arbeiten`))','''e(`h2`,{},h(`Was ist AlpineOffice?`)),e(`p`,{},h(`AlpineOffice ist ein Open-Source-Projekt aus Österreich von der IT Return GmbH. Die Office-Suite verbindet Textverarbeitung, Tabellen, Präsentationen, Notizen, PDF-Werkzeuge und Zeichnungen in einer Anwendung.`)),e(`p`,{},h(`Das Ziel ist eine einfach bedienbare, unabhängige Office-Suite. Dokumente werden lokal auf deinem Gerät gespeichert; ein Benutzerkonto ist nicht erforderlich.`)),e(`p`,{},e(`a`,{href:`https://github.com/mariostelzhamer7-code/AlpineOffice-Web`,target:`_blank`,rel:`noopener noreferrer`},h(`Projekt auf GitHub`))),e(`h2`,{},h(`Installieren und offline arbeiten`))''')
# Save explicit editor selection before async import and modal. Trim phantom paragraph boundaries
# when the real selected characters belong to just one block.
rep('async function We(mode){let{openMailMerge:e}',r'''function alpTextRange(selection){
 const range=selection?.cloneRange();if(!range||range.collapsed)return range;
 const walker=document.createTreeWalker(i,NodeFilter.SHOW_TEXT),parts=[];
 while(walker.nextNode()){const node=walker.currentNode;if(!range.intersectsNode(node)||node.parentElement.closest("[contenteditable=false]"))continue;
 const start=node===range.startContainer?range.startOffset:0,end=node===range.endContainer?range.endOffset:node.length;if(end>start)parts.push({node,start,end,block:node.parentElement.closest("p,div,li,td,th,h1,h2,h3,h4,h5,h6,blockquote")});}
 if(parts.length&&parts.every(x=>x.block===parts[0].block)){range.setStart(parts[0].node,parts[0].start);range.setEnd(parts.at(-1).node,parts.at(-1).end)}
 return range;
}
async function We(mode){const selection=alpTextRange(U());let{openMailMerge:e}''')
rep('Ue,e=>p(`insertText`,e),mode,alpPrintLetters,alpPdfLetters)', 'Ue,e=>p(`insertText`,e,selection),mode,alpPrintLetters,alpPdfLetters)')
rep('field("name","nachname","lastname","surname","familyname")','field("name","zuname","nachname","lastname","surname","familyname")')
# Conservative offline grammar additions, context-specific fixed phrases and common orthography.
rep('const ignored=new Set;const known={vortiele:', 'const ignored=new Set;const known={auswhal:"Auswahl",vortiele:')
rep('for(const match of run.text.matchAll(/\\baufjedenfall\\b/giu))',r'''for(const match of run.text.matchAll(/\bmit[ \t]+freundliche(?:n|m|r|s)?[ \t]+grüßen\b/giu)){const fixed=(/^[A-Z]/.test(match[0])?"Mit":"mit")+" freundlichen Grüßen";if(match[0]!==fixed)push(run,match.index,match.index+match[0].length,fixed,"Grußformel – Dativ und Großschreibung")}
for(const match of run.text.matchAll(/\b(?:vielen dank|herzlichen dank|guten morgen|guten abend|gute nacht|sehr geehrte damen und herren)\b/giu)){const fixed=match[0].replace(/\b(dank|morgen|abend|nacht|damen|herren)\b/gi,w=>w[0].toUpperCase()+w.slice(1).toLowerCase());if(fixed!==match[0])push(run,match.index,match.index+match[0].length,fixed,"Großschreibung in Grußformeln")}
for(const match of run.text.matchAll(/\baufjedenfall\b/giu))''')
# Named character styles, retaining the chosen ID through sanitization/export.
styles=[('Emphasis','Hervorhebung',{'italic':True}),('IntenseEmphasis','Intensive Hervorhebung',{'italic':True,'bold':True,'color':'245687'}),('Strong','Stark',{'bold':True}),('SubtleEmphasis','Dezente Hervorhebung',{'italic':True,'color':'64748B'}),('SubtleReference','Dezenter Verweis',{'color':'245687','smallCaps':True}),('IntenseReference','Intensiver Verweis',{'bold':True,'color':'245687','smallCaps':True})]
import json
styles_json=json.dumps(styles,ensure_ascii=False,separators=(',',':'))
rep('const tabStop=/^(P|DIV|H[1-6]|LI|BLOCKQUOTE)$/.test(e.tagName)', '''const charStyle=e.tagName==="SPAN"&&["Emphasis","IntenseEmphasis","Strong","SubtleEmphasis","SubtleReference","IntenseReference"].includes(e.dataset.alpCharStyle)?e.dataset.alpCharStyle:"";
const tabStop=/^(P|DIV|H[1-6]|LI|BLOCKQUOTE)$/.test(e.tagName)''')
rep('if(t){e.setAttribute(`src`,t),e.setAttribute(`alt`,r||``);','if(charStyle)e.dataset.alpCharStyle=charStyle;if(t){e.setAttribute(`src`,t),e.setAttribute(`alt`,r||``);')
rep('let Ht={Start:[', '''function alpCharacterStyles(){
 const selection=alpTextRange(V());if(!selection||selection.collapsed){r.notice("Markiere zuerst Text im Dokument.");return}
 const styles='''+styles_json+''';
 alpChoice("Zeichenformatvorlagen",styles.map(([id,name])=>[id,name]),id=>{
 const spec=styles.find(x=>x[0]===id)[2],walker=document.createTreeWalker(i,NodeFilter.SHOW_TEXT),parts=[];
 while(walker.nextNode()){const node=walker.currentNode;if(!selection.intersectsNode(node)||node.parentElement.closest("[contenteditable=false]"))continue;const start=node===selection.startContainer?selection.startOffset:0,end=node===selection.endContainer?selection.endOffset:node.length;if(end>start)parts.push({node,start,end})}
 const inserted=[];for(const {node,start,end} of parts.reverse()){const range=document.createRange();range.setStart(node,start);range.setEnd(node,end);const span=e("span",{"data-alp-char-style":id});if(spec.bold)span.style.fontWeight="bold";if(spec.italic)span.style.fontStyle="italic";if(spec.color)span.style.color="#"+spec.color;if(spec.smallCaps)span.style.fontVariantCaps="small-caps";range.surroundContents(span);inserted.unshift(span)}
 if(inserted.length){i.focus();const range=document.createRange();range.setStartBefore(inserted[0]);range.setEndAfter(inserted.at(-1));getSelection().removeAllRanges();getSelection().addRange(range);i.dispatchEvent(new Event("input"));r.notice("Zeichenformatvorlage angewendet.")}
 });
}
let Ht={Start:[''')
# Use existing group launcher, not another oversized tile.
rep('H(`Eigene`,`Aa+`,()=>Qe(r,i,U(),M),!1,`Eigene Formatvorlagen`)','H(`Eigene`,`Aa+`,()=>alpChoice("Formatvorlagen",[["paragraph","Absatzformatvorlagen"],["character","Zeichenformatvorlagen"]],kind=>kind==="character"?alpCharacterStyles():Qe(r,i,U(),M)),!1,`Eigene Formatvorlagen`)')
# Apply native character style references and define them in generated DOCX.
dr('function p_(e,t){let n={...t},r=e.tagName;', 'function p_(e,t){let n={...t},r=e.tagName;if(["Emphasis","IntenseEmphasis","Strong","SubtleEmphasis","SubtleReference","IntenseReference"].includes(e.dataset.alpCharStyle))n.style=e.dataset.alpCharStyle;')
dr('paragraphStyles:[...s_.map','characterStyles:'+styles_json.replace('"italic":','"italics":')+'.map(([id,name,run])=>({id,name,basedOn:"DefaultParagraphFont",run})),paragraphStyles:[...s_.map')
dr('span.textContent=txt(run);for(const st of chain(val(rpr,"rStyle")))','span.textContent=txt(run);const charId=val(rpr,"rStyle");if(["Emphasis","IntenseEmphasis","Strong","SubtleEmphasis","SubtleReference","IntenseReference"].includes(charId))span.dataset.alpCharStyle=charId;for(const st of chain(val(rpr,"rStyle")))')
# Paragraph selection: do not format neighboring paragraphs whose boundary alone is selected.
rep('t.intersectsNode(e)&&![...e.children].some(e=>F.test(e.tagName)&&t.intersectsNode(e))','''t.intersectsNode(e)&&!( !t.collapsed && ((e.contains(t.endContainer)&&t.endOffset===0&&(()=>{const q=document.createRange();q.selectNodeContents(e);q.setEnd(t.endContainer,t.endOffset);return !q.toString()&&!q.cloneContents().querySelector("img,br")})())||(e.contains(t.startContainer)&&(()=>{const q=document.createRange();q.selectNodeContents(e);q.setStart(t.startContainer,t.startOffset);return !q.toString()&&!q.cloneContents().querySelector("img,br")})())))&&![...e.children].some(e=>F.test(e.tagName)&&t.intersectsNode(e))''')
s=s.replace('`0.1.61`','`0.1.62`').replace('"Version 0.1.61"','"Version 0.1.62"')
js.write_text(s);doc.write_text(d)
renames={js.name:js.name.replace('-0161.','-0162.'),css.name:css.name.replace('-0161.','-0162.'),doc.name:doc.name.replace('-0160.','-0162.')}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,doc):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0162-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],sw.read_text()))
