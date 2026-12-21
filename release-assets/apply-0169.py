import sys,re,json,hashlib
from pathlib import Path
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0168.js'));css=next(assets.glob('index-*-0168.css'));sw=root/'sw.js';html=root/'index.html';worker=assets/'proof-worker-0165.js';s=js.read_text()
def rep(a,b):
 global s
 assert a in s,a[:150]
 s=s.replace(a,b,1)
# Original, editable template contents, with categories. Existing templates stay available.
def p(txt):return '<p>'+txt+'</p>'
def h2(txt):return '<h2 style="color:#245687">'+txt+'</h2>'
def title(txt,sub='',color='#245687'):
 return '<h1 style="font-size:28pt;color:'+color+'">'+txt+'</h1>'+('<p style="font-size:14pt;color:#52677b">'+sub+'</p>' if sub else '')+'<p><br></p>'
def table(rows):
 return '<table style="width:100%;border-collapse:collapse"><tbody>'+''.join('<tr>'+''.join(('<th' if j==0 else '<td')+' style="border:1px solid #9aafc3;padding:6px;'+('background-color:#e4edf5' if j==0 else '')+'">'+v+('</th>' if j==0 else '</td>') for v in row)+'</tr>' for j,row in enumerate(rows))+'</tbody></table>'
def list_(values):return '<ul>'+''.join('<li>'+v+'</li>' for v in values)+'</ul>'
def sections(*pairs):return ''.join(h2(a)+p(b) for a,b in pairs)
templates=[
 ('Leeres Dokument','Allgemein','<p><br></p>'),
 ('Geschäftsbrief','Geschäftlich',title('Firmenname','Straße · PLZ Ort · E-Mail')+p('Empfänger/in<br>Adresse<br>PLZ Ort')+p('Ort, Datum')+h2('Betreff')+p('Sehr geehrte Damen und Herren,')+p('Ihr Anliegen …')+p('Mit freundlichen Grüßen<br>Name')),
 ('Angebot','Geschäftlich',title('Angebot','Angebotsnummer · Datum · Gültigkeit')+p('An: Kundin / Kunde')+table([['Pos.','Leistung','Menge','Preis'],['1','Beschreibung','1','€ 0,00'],['','Gesamt','','€ 0,00']])+sections(('Konditionen','Zahlungs- und Lieferbedingungen'),('Kontakt','Name · Telefonnummer'))),
 ('Protokoll','Geschäftlich',title('Besprechungsprotokoll','Datum · Ort · Teilnehmende')+sections(('Ziel','Thema der Besprechung'),('Ergebnisse','Beschlüsse und offene Punkte'))+table([['Aufgabe','Verantwortlich','Termin'],['','', '']])),
 ('Agenda','Geschäftlich',title('Tagesordnung','Besprechung · Datum · Uhrzeit')+table([['Zeit','Thema','Person'],['09:00','Begrüßung',''],['09:15','Besprechung',''],['10:00','Nächste Schritte','']])),
 ('Projektplan','Geschäftlich',title('Projektplan','Projektname · Zeitraum')+sections(('Zielsetzung','Ziel und erwartetes Ergebnis'),('Umfang','Aufgaben und Meilensteine'))+table([['Meilenstein','Termin','Status'],['Start','','Offen'],['Abschluss','','Offen']])),
 ('Bericht','Geschäftlich',title('Bericht','Autor/in · Datum')+sections(('Zusammenfassung','Wichtigste Erkenntnisse'),('Ausgangslage','Hintergrund'),('Ergebnisse','Feststellungen'),('Empfehlungen','Nächste Schritte'))),
 ('Lieferschein','Geschäftlich',title('Lieferschein','Lieferscheinnummer · Datum')+p('Lieferadresse:')+table([['Artikel','Beschreibung','Menge'],['','','']])+p('Empfang bestätigt: __________________')),
 ('Rechnung – Textdokument','Geschäftlich',title('Rechnung','Rechnungsnummer · Datum')+p('Aussteller · Anschrift · UID (falls erforderlich)')+p('Rechnungsempfänger · Anschrift')+table([['Leistung','Menge','Betrag'],['','1','€ 0,00'],['Netto','','€ 0,00'],['Umsatzsteuer','','€ 0,00'],['Gesamt','','€ 0,00']])+p('Zahlungsinformationen · Fälligkeit')),
 ('Bewerbung','Bewerbung',title('Bewerbung','Vorname Nachname · Kontakt')+p('Unternehmen<br>Ansprechperson<br>Adresse')+h2('Bewerbung als …')+p('Sehr geehrte Damen und Herren,')+sections(('Motivation','Warum diese Stelle interessant ist'),('Qualifikation','Relevante Erfahrung und Fähigkeiten'))+p('Mit freundlichen Grüßen<br>Vorname Nachname')),
 ('Lebenslauf – Modern','Bewerbung',title('VORNAME NACHNAME','Berufsprofil · E-Mail · Telefon','#167c87')+sections(('Kurzprofil','Stärken, Interessen und Erfahrung'),('Berufserfahrung','Zeitraum | Unternehmen | Tätigkeit'),('Ausbildung','Zeitraum | Bildungseinrichtung'),('Kompetenzen','Sprachen · IT · weitere Kenntnisse'))),
 ('Schulreferat','Schule & Studium',title('Referat','Thema · Name · Klasse')+sections(('Einleitung','Weshalb ist das Thema wichtig?'),('Hauptteil','Wichtige Informationen und Beispiele'),('Fazit','Zusammenfassung'),('Quellen','Quellenverzeichnis'))),
 ('Deckblatt','Schule & Studium','<h1 style="text-align:center;font-size:30pt;color:#245687">TITEL DER ARBEIT</h1><p style="text-align:center;font-size:16pt">Untertitel</p><p><br></p><p><br></p><p style="text-align:center">Name<br>Schule / Kurs<br>Abgabedatum</p>'),
 ('Lernzettel','Schule & Studium',title('Lernzettel','Fach · Thema · Termin')+h2('Kernbegriffe')+table([['Begriff','Erklärung'],['',''],['','']])+h2('Merksätze')+list_(['Wichtiger Punkt','Beispiel'])+h2('Übungsfragen')+p('1. ')),
 ('Hausarbeit','Schule & Studium',title('Hausarbeit','Thema · Name · Datum')+sections(('1. Einleitung','Fragestellung'),('2. Hauptteil','Analyse und Argumentation'),('3. Schluss','Ergebnis'),('Literatur','Quellen'))),
 ('Einladung','Privat',title('Herzliche Einladung','Gemeinsam feiern','#82558e')+p('Wir laden dich herzlich ein!')+sections(('Wann?','Datum und Uhrzeit'),('Wo?','Veranstaltungsort'),('Rückmeldung','Kontakt und Zusage'))),
 ('Rezept','Privat',title('Mein Rezept','Portionen · Zubereitungszeit','#478252')+h2('Zutaten')+list_(['Zutat und Menge','Zutat und Menge'])+h2('Zubereitung')+'<ol><li>Vorbereiten</li><li>Zubereiten</li><li>Servieren</li></ol>'),
 ('Checkliste','Privat',title('Checkliste','Thema · Datum')+p('☐ Erster Punkt')+p('☐ Zweiter Punkt')+p('☐ Dritter Punkt')+h2('Notizen')+p('')),
 ('Reiseplan','Privat',title('Reiseplan','Reiseziel · Zeitraum')+table([['Datum','Ort / Aktivität','Notizen'],['','',''],['','','']])+sections(('Unterkunft','Adresse und Kontakt'),('Packliste','Wichtige Dinge'))),
 ('Vereinsnewsletter','Publikationen',title('Vereinsnachrichten','Ausgabe · Monat · Jahr','#176f8b')+sections(('Aktuelles','Neuigkeiten aus dem Verein'),('Veranstaltungen','Termine und Treffpunkte'),('Kontakt','Ansprechperson und E-Mail'))),
 ('Flyer','Publikationen',title('NEUES ENTDECKEN','Veranstaltung · Angebot','#136a84')+p('Eine kurze Beschreibung.')+h2('Das erwartet dich')+list_(['Highlight 1','Highlight 2','Highlight 3'])+h2('Wann und wo?')+p('Datum · Ort · Kontakt')),
 ('Pressemitteilung','Publikationen',title('Pressemitteilung','Ort · Datum')+h2('Überschrift der Meldung')+p('Kernaussage in wenigen Sätzen.')+sections(('Hintergrund','Weitere Informationen'),('Pressekontakt','Name · Telefon · E-Mail'))),
 ('Urkunde','Privat','<h1 style="text-align:center;font-size:34pt;color:#9a7629">URKUNDE</h1><p style="text-align:center;font-size:15pt">Diese Urkunde erhält</p><h2 style="text-align:center;color:#245687;font-size:24pt">Vorname Nachname</h2><p style="text-align:center">für besondere Leistungen</p><p><br></p><p style="text-align:center">Ort, Datum · Unterschrift</p>'),
]
data=json.dumps([[name,'writer',{'html':body},cat] for name,cat,body in templates],ensure_ascii=False,separators=(',',':'))
rep(']],Sn=document.querySelector(`#app`)',' ,...'+data+'],Sn=document.querySelector(`#app`)') if False else None
# The final existing template entry contains the closing bracket; append to the array.
rep(']],Sn=document.querySelector(`#app`)','],...'+data+'],Sn=document.querySelector(`#app`)')
a=s.index('function dr(){');b=s.index('function fr(){',a)
s=s[:a]+'''function dr(full=false){
 const categories={Brief:"Geschäftlich",Rechnung:"Geschäftlich",Newsletter:"Publikationen",Lebenslauf:"Bewerbung",Präsentation:"Weitere Anwendungen","To-do-Liste":"Weitere Anwendungen",Zeichnung:"Weitere Anwendungen"};
 const category=x=>x[3]||categories[x[0]]||"Allgemein";
 const card=([name,kind,data,cat],preview=false)=>{
  const button=t("",$(()=>Q(kind,h(name),ur(kind,data))),{class:preview?"template alp-template-card":"template","aria-label":h(name),type:"button"});
  if(preview&&kind==="writer"){
   const sample=e("div",{class:"alp-template-sample","aria-hidden":"true"});const doc=e("div",{class:"alp-template-mini"});doc.innerHTML=G(data.html);sample.append(doc);button.append(sample)
  }else button.append(e("span",{class:"template-paper",style:"--module:"+bn[kind][3]},zn(kind)));
  button.append(e("strong",{},h(name)));if(preview)button.append(e("small",{},category([name,kind,data,cat])));
  return button;
 };
 if(!full)return e("div",{class:"template-list"},...xn.slice(0,7).map(x=>card(x)));
 const search=e("input",{type:"search",placeholder:"Vorlagen suchen …","aria-label":"Vorlagen suchen"}),filter=e("select",{"aria-label":"Vorlagenkategorie"},...["Alle Kategorien","Allgemein","Geschäftlich","Bewerbung","Schule & Studium","Privat","Publikationen","Weitere Anwendungen"].map(x=>e("option",{value:x},x))),result=e("div",{class:"alp-template-gallery"}),count=e("p",{"aria-live":"polite",class:"alp-template-count"});
 function render(){const q=search.value.toLocaleLowerCase("de").trim(),c=filter.value;const matches=xn.filter(x=>(c==="Alle Kategorien"||category(x)===c)&&(!q||(x[0]+" "+category(x)).toLocaleLowerCase("de").includes(q)));count.textContent=matches.length+" Vorlagen";result.replaceChildren(...matches.map(x=>card(x,true)));if(!matches.length)result.append(e("p",{},"Keine passende Vorlage gefunden."))}
 search.addEventListener("input",render);filter.addEventListener("change",render);render();return e("section",{class:"alp-template-library"},e("div",{class:"alp-template-controls"},search,filter),count,result)
}'''+s[b:]
rep('h(`Vorlagen`)),e(`div`,{class:`panel`},dr()))','h(`Vorlagen`)),e(`div`,{class:`panel`},dr(true)))')
# Dictionary engine reused. Manage personal words and temporary ignores in this Writer instance.
a=s.index('async function alpDictionary(){');b=s.index('let alpThesaurusCache;',a)
s=s[:a]+r'''const alpProofSession=new Set;
const alpPersonalKey="alpine-proof-ignored";
function alpPersonal(){try{const data=JSON.parse(localStorage.getItem(alpPersonalKey)||"[]");return new Set(Array.isArray(data)?data.filter(v=>typeof v==="string"):[])}catch{return new Set}}
function alpPersonalSave(words){localStorage.setItem(alpPersonalKey,JSON.stringify([...words].sort((a,b)=>a.localeCompare(b,"de"))))}
function alpManageWords(){const words=alpPersonal(),entry=e("input",{type:"text","aria-label":"Neues Wörterbuchwort",placeholder:"Wort hinzufügen"}),list=e("div",{class:"alp-personal-list"}),status=e("p",{"aria-live":"polite"});function draw(){list.replaceChildren(...[...words].sort((a,b)=>a.localeCompare(b,"de")).map(word=>e("div",{class:"alp-feature-row"},e("strong",{},word),e("button",{type:"button","aria-label":word+" entfernen",onclick:()=>{words.delete(word);alpPersonalSave(words);draw()}},"Entfernen"))));status.textContent=words.size+" persönliche Wörter"}
 const form=e("form",{onsubmit:ev=>{ev.preventDefault();const word=entry.value.trim().normalize("NFC");if(!/^[\p{L}][\p{L}'’\-]{0,79}$/u.test(word)){status.textContent="Bitte ein einzelnes Wort eingeben.";return}words.add(word);alpPersonalSave(words);entry.value="";draw()}},entry,e("button",{type:"submit"},"Hinzufügen"));draw();r.show("Persönliches Wörterbuch",e("div",{class:"alp-feature-list"},e("p",{},"Eigene Wörter bleiben auf diesem Gerät gespeichert."),form,status,list,e("button",{type:"button",onclick:()=>alpDictionary()},"Zur Wörterbuchprüfung"))) }
function alpCollectWords(){const words=new Map(),groups=new Map(),walk=document.createTreeWalker(i,NodeFilter.SHOW_TEXT|NodeFilter.SHOW_ELEMENT,{acceptNode:n=>{const el=n.nodeType===3?n.parentElement:n;if(el.closest("[contenteditable=false]"))return NodeFilter.FILTER_REJECT;return n.nodeType===3||n.nodeName==="BR"?NodeFilter.FILTER_ACCEPT:NodeFilter.FILTER_SKIP}});while(walk.nextNode()){const node=walk.currentNode,el=node.nodeType===3?node.parentElement:node,block=el.closest("p,h1,h2,h3,h4,h5,h6,li,td,th,div,blockquote")||i;if(!groups.has(block))groups.set(block,{text:"",parts:[]});const group=groups.get(block);if(node.nodeType!==3){group.text+=" ";continue}group.parts.push({node,start:group.text.length,end:group.text.length+node.data.length});group.text+=node.data}
 let limited=false;for(const group of groups.values()){const skip=[...group.text.matchAll(/(?:https?:\/\/|www\.)\S+|[\w.+-]+@[\w.-]+\.[a-z]{2,}/giu)].map(m=>[m.index,m.index+m[0].length]);for(const m of group.text.matchAll(/[\p{L}][\p{L}'’\-\u00ad]{1,}/gu)){const word=m[0].replace(/\u00ad/g,"").normalize("NFC");if(skip.some(([a,b])=>m.index>=a&&m.index<b)||/^[\p{Lu}]{2,}$/u.test(word))continue;if(!words.has(word)&&words.size>=5000){limited=true;continue}const a=group.parts.find(x=>m.index>=x.start&&m.index<x.end),b=group.parts.find(x=>m.index+m[0].length>x.start&&m.index+m[0].length<=x.end);if(!a||!b)continue;const range=document.createRange();range.setStart(a.node,m.index-a.start);range.setEnd(b.node,m.index+m[0].length-b.start);if(!words.has(word))words.set(word,[]);words.get(word).push(range)}}return {words,limited}}
async function alpDictionary(){
 const {words,limited}=alpCollectWords(),personal=alpPersonal(),isIgnored=word=>personal.has(word)||alpProofSession.has(word),language=M.proofLanguage||i.lang||"de-AT",host=e("div",{class:"alp-feature-list"},e("p",{},"Wörterbuch wird lokal geladen …"));
 r.show("Wörterbuchprüfung (Deutsch)",host);
 const toolbar=()=>e("div",{class:"alp-proof-actions"},e("button",{type:"button",onclick:()=>alpCheckText()},"Grammatik und Zeichensetzung"),e("button",{type:"button",onclick:alpManageWords},"Persönliches Wörterbuch"));
 if(!language.startsWith("de")){host.replaceChildren(e("p",{},"Das lokale Wörterbuch unterstützt Deutsch. Für andere Sprachen steht die browsergestützte Rechtschreibprüfung zur Verfügung."),toolbar());return}
 const candidates=[...words.keys()].filter(w=>!isIgnored(w));try{let issues=[],capped=false;for(let start=0;start<candidates.length;start+=100){const result=await alpProofRequest({mode:"scan",words:candidates.slice(start,start+100),language});if(!host.isConnected)return;issues.push(...result.issues);if(issues.length>=150){capped=start+100<candidates.length||issues.length>150;issues=issues.slice(0,150);break}host.firstChild.textContent="Prüfe "+Math.min(start+100,candidates.length)+" von "+candidates.length+" Wörtern …"}
 const resultCount=e("p",{"aria-live":"polite"});const issueList=e("div",{class:"alp-proof-results"});function count(){const n=issueList.children.length;resultCount.textContent=n?n+" möglicherweise unbekannte Wörter.":"Keine weiteren unbekannten Wörter in der geprüften Auswahl."}
 host.replaceChildren(toolbar(),resultCount,e("small",{},"Deutsch · lokale Wörterbuchprüfung. Eigennamen und seltene Zusammensetzungen können Hinweise auslösen."),issueList);if(limited||capped)host.append(e("p",{},"Begrenzte Prüfung: höchstens 5.000 verschiedene Wörter und 150 Treffer pro Durchgang."));
 for(const word of issues){const ranges=words.get(word),opts=e("div",{class:"alp-proof-actions"}),row=e("div",{class:"alp-proof-row"},e("strong",{},word+" ("+ranges.length+"×)"),opts);
 const remove=()=>{row.remove();count()};const apply=(replacement,all)=>{if(!replacement||replacement===word)return;const fresh=alpCollectWords().words.get(word)||[];let targets=all?fresh.slice().reverse():fresh.slice(0,1);r.close();for(const range of targets){if(i.contains(range.commonAncestorContainer)&&range.toString().replace(/\u00ad/g,"").normalize("NFC")===word)p("insertText",replacement,range)}alpDictionary()};
 const custom=e("input",{type:"text","aria-label":"Korrektur für "+word,placeholder:"Eigene Korrektur",value:""});
 opts.append(e("button",{type:"button",onclick:()=>{const range=alpCollectWords().words.get(word)?.[0];if(!range)return;r.close();i.focus();const selection=getSelection();selection.removeAllRanges();selection.addRange(range);range.startContainer.parentElement.scrollIntoView({block:"center"})}},"Anzeigen"),
 e("button",{type:"button",onclick:async ev=>{ev.currentTarget.disabled=true;const choices=e("div",{class:"alp-proof-suggestions"},e("span",{},"Suche …"));row.append(choices);try{const result=await alpProofRequest({mode:"suggest",word,language});choices.replaceChildren(...(result.suggestions.length?result.suggestions.map(v=>e("button",{type:"button",onclick:()=>{custom.value=v;custom.focus()}},v)):[e("small",{},"Keine Vorschläge")]))}catch(err){choices.textContent=err.message}}},"Vorschläge"),
 e("button",{type:"button",onclick:()=>{alpProofSession.add(word);remove()}},"Ignorieren"),
 e("button",{type:"button",onclick:()=>{personal.add(word);alpPersonalSave(personal);remove()}},"Zum Wörterbuch hinzufügen"));
 const edit=e("div",{class:"alp-proof-actions"},custom,e("button",{type:"button",onclick:()=>apply(custom.value.trim(),false)},"Ändern"),e("button",{type:"button",onclick:()=>apply(custom.value.trim(),true)},"Alle ändern"));row.append(edit);issueList.append(row)}
 count()}catch(err){if(host.isConnected)host.replaceChildren(toolbar(),e("p",{},"Wörterbuchprüfung nicht verfügbar: "+err.message))}
}
'''+s[b:]
# Improve selected German grammar patterns without guessing ambiguous 'sie' and 'das/dass'.
rep('const ignored=new Set;const known={','const ignored=new Set;const known={'
    'accesoire:"Accessoire",akkustik:"Akustik",apell:"Appell",bissher:"bisher",doofe:"doofe",eleminieren:"eliminieren",exestieren:"existieren",'
    'falscheweise:"fälschlicherweise",gallerie:"Galerie",gratulazion:"Gratulation",instandhaltung:"Instandhaltung",'
    'interpetieren:"interpretieren",komunikation:"Kommunikation",konkurenz:"Konkurrenz",'
    'mimimum:"Minimum",nivo:"Niveau",paralell:"parallel",probelm:"Problem",'
    'quallität:"Qualität",rückmeldungg:"Rückmeldung",schwirig:"schwierig",sylvester:"Silvester",'
    'tolleranz:"Toleranz",unwarscheinlich:"unwahrscheinlich",veröffentlichtung:"Veröffentlichung",wiederspruchs:"Widerspruchs",'
    'zurük:"zurück",zusammenfasung:"Zusammenfassung",')
# Remove incorrect / unnecessary entries (including ambiguous name spellings).
s=s.replace('doofe:"doofe",','').replace('instandhaltung:"Instandhaltung",','').replace('','').replace('sylvester:"Silvester",','').replace('soviele:"so viele",soviel:"so viel",','')
# Additional high-confidence verb forms and common spacing rules; punctuation skip URLs.
rep('return result.filter(issue=>!ignored.has(issue.label+"|"+issue.original)).slice(0,200);',r'''for(const run of runs){if((M.proofLanguage||i.lang||"de").startsWith("de")){
  for(const [forms,expected] of [
   [["gehe","gehst","geht","gehen"],{ich:"gehe",du:"gehst",er:"geht",es:"geht",wir:"gehen",ihr:"geht"}],
   [["mache","machst","macht","machen"],{ich:"mache",du:"machst",er:"macht",es:"macht",wir:"machen",ihr:"macht"}],
   [["möchte","möchtest","möchten","möchtet"],{ich:"möchte",du:"möchtest",er:"möchte",es:"möchte",wir:"möchten",ihr:"möchtet"}],
   [["soll","sollst","sollen","sollt"],{ich:"soll",du:"sollst",er:"soll",es:"soll",wir:"sollen",ihr:"sollt"}]
  ])for(const match of run.text.matchAll(new RegExp("(?<![\\p{L}])(ich|du|er|es|wir|ihr) +("+forms.join("|")+")(?![\\p{L}])","giu"))){const wanted=expected[match[1].toLowerCase()];if(wanted&&match[2].toLowerCase()!==wanted)push(run,match.index,match.index+match[0].length,match[1]+" "+wanted,"Mögliche falsche Verbform")}
  for(const match of run.text.matchAll(/(?<![\p{L}])(?:von neuem|im übrigen)(?![\p{L}])/giu)){const fixed=match[0].replace(/(neuem|übrigen)$/iu,v=>v[0].toLocaleUpperCase("de")+v.slice(1));if(fixed!==match[0])push(run,match.index,match.index+match[0].length,fixed,"Großschreibung fester Wendungen")}
 }}
 return result.filter(issue=>!ignored.has(issue.label+"|"+issue.original)).slice(0,200);''')
rep('Weitere Wörter markiert die Rechtschreibprüfung des Browsers; kein vollständiges Grammatik-Wörterbuch.','Für weitere Schreibfehler das lokale Wörterbuch öffnen. Grammatikregeln sind Hinweise, keine vollständige Sprachprüfung.')
rep('e("small",{},"Offline-Regelprüfung','e("button",{type:"button",onclick:alpDictionary},"Deutsches Wörterbuch prüfen"),e("small",{},"Offline-Regelprüfung')
rep('i.addEventListener(`keydown`,e=>{if((e.ctrlKey||e.metaKey)&&e.key==="Enter")','i.addEventListener(`keydown`,e=>{if(e.key==="F7"){e.preventDefault();alpCheckText();return}if((e.ctrlKey||e.metaKey)&&e.key==="Enter")')
# Austria-specific standard German and common Austrian inflections, available offline.
w=worker.read_text()
w=w.replace('self.onmessage=',r'''const alpAustria=new Set("Jänner Jänners Jännern Feber Febers Marille Marillen Marillenmarmelade Topfen Topfens Topfenknödel Erdäpfel Erdapfel Erdäpfeln Paradeiser Paradeisern Karfiol Karfiols Fisolen Melanzani Obers Schlagobers Kren Krenwurzel Sackerl Sackerln Semmel Semmeln Weckerl Weckerln Jause Jausen Jausenbrot Kassa Kassen Kassabon Kassabons Trafik Trafiken Beistrich Beistriche Beistrichen Matura Maturant Maturantin Maturanten Maturantinnen maturieren maturiert Ansuchen Ansuchens heuer heurig heurige heurigen heuriger heuriges weiters Pickerl Vignette Grätzl Stiege Stiegen Gehsteig Gehsteige Mistkübel Mistkübeln Bankomat Bankomaten Lehrling Lehrlinge Lehrlingen Zuckerl Gewand Gewandes Gewänder Ordination Ordinationen Spital Spitäler Spitälern Dienstnehmer Dienstnehmerin Dienstnehmerinnen Dienstnehmern Sessel Sesseln Faschiertes faschiert faschierte faschierten Ribisel Ribiseln Krapfen Powidl Palatschinke Palatschinken Zwetschke Zwetschken Zwetschkenröster Gelse Gelsen Häferl Häferln".split(" "));
function alpAustrian(word,language){return language==="de-AT"&&alpAustria.has(word)}
self.onmessage=''').replace('if(!checker.check(word)&&!alpCompound(checker,word))','if(!alpAustrian(word,data.language)&&!checker.check(word)&&!alpCompound(checker,word))').replace('checker.suggest(data.word,3)','checker.suggest(data.word,5)')
worker.write_text(w)
css.write_text(css.read_text()+'''
.alp-template-library{padding:10px;display:grid;gap:12px}
.alp-template-controls{display:flex;gap:10px;flex-wrap:wrap}
.alp-template-controls input{flex:1;min-width:180px}.alp-template-controls select{min-width:160px}
.alp-template-count{margin:0;color:var(--muted,#667382);font-size:13px}
.alp-template-gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(154px,1fr));gap:13px}
.alp-template-card{min-width:0;text-align:left;display:flex;flex-direction:column;gap:6px;padding:10px!important;border-radius:8px;overflow:hidden}
.alp-template-card strong{white-space:normal;line-height:1.25;color:inherit;font-size:13px}.alp-template-card small{font-size:11px;color:var(--muted,#697889)}
.alp-template-sample{height:142px;overflow:hidden;position:relative;width:100%;background:#e5eaf0;border-radius:5px;pointer-events:none}
.alp-template-mini{position:absolute;background:white;color:#1c2935;box-shadow:0 2px 6px #46596933;left:50%;top:9px;width:210mm;min-height:297mm;padding:18mm;box-sizing:border-box;transform:translateX(-50%) scale(.14);transform-origin:top center;font:12pt Arial;line-height:1.23}
.alp-template-mini p{margin:0 0 7pt}.alp-template-mini h1,.alp-template-mini h2{margin:0 0 9pt}.alp-template-mini table{font:12pt Arial}.alp-template-card .template-paper{height:142px;width:100%}
.alp-proof-actions{display:flex;gap:6px;flex-wrap:wrap;align-items:center}.alp-proof-actions input{min-width:120px;flex:1}
.alp-proof-row{border:1px solid #bdcad7;border-radius:8px;padding:10px;display:grid;gap:8px}.alp-proof-results,.alp-personal-list{display:grid;gap:8px}
.alp-proof-suggestions{display:flex;gap:6px;flex-wrap:wrap}.alp-feature-list form{display:flex;gap:6px;flex-wrap:wrap}
''')
s=s.replace('`0.1.68`','`0.1.69`').replace('"Version 0.1.68"','"Version 0.1.69"');js.write_text(s)
renames={p.name:p.name.replace('-0168.','-0169.') for p in (js,css)};renames[worker.name]='proof-worker-0169.js'
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,worker):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-proof-0169-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],v)
match=re.search(r"const files = (\[.*?\]);",v);files=json.loads(match[1]);required=['assets/'+n for n in ('proof-de.dic','proof-de.aff','proof-typo.js','proof-worker-0169.js','proof-dictionary-license.txt','proof-typo-license.txt','proof-GPL-2-and-3.txt')];assert all((root/x).is_file() for x in required), 'Offline dictionary assets missing';files=list(dict.fromkeys([x for x in files if x!='assets/proof-worker-0165.js']+[x for x in required if (root/x).exists()]));v=v[:match.start(1)]+json.dumps(files)+v[match.end(1):];sw.write_text(v)
