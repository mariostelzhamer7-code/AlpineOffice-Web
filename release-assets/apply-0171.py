import sys,re,json,hashlib
from pathlib import Path
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0170.js'));css=next(assets.glob('index-*-0170.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
def rep(a,b):
 global s
 assert a in s,a[:150]
 s=s.replace(a,b,1)
# Use the header's actual text alignment for the native inline page field, rather than a separate column.
rep('alpChoice("Seitenzahlen",[["top-left","Oben links"]','alpChoice("Seitenzahlen",[["top-inline","Kopfzeile – hinter dem Text"],["top-left","Oben links"]')
rep('M.alpHeaderNumber=top?value.slice(4):""','M.alpHeaderNumber=top?(value==="top-inline"?alpHeaderSettings(M).align:value.slice(4)):""')
# Explicit, opt-in cleanup of empty neighboring paragraphs only, never tables, breaks, fields or graphics.
rep('function ze(n,r,i){', '''function alpReplaceAdjacentBlanks(blocks,paper){let removed=0;const blank=node=>node&&node.parentElement===paper&&/^(P|DIV)$/.test(node.tagName)&&!node.textContent.replace(/[\\s\\u00a0\\u200b\\u00ad]/g,"")&&!node.matches("[data-writer-pagination],[data-page-break],[data-alp-section],[data-alp-column-break],[data-alpine-toc]")&&[...node.querySelectorAll("*")].every(el=>/^(BR|SPAN|FONT|B|STRONG|I|EM|U|S)$/.test(el.tagName)&&!el.matches("[data-alp-field],[data-alp-bookmark],[data-writer-tab],[data-alp-footnote],[contenteditable=false],[id]"));for(const block of blocks){if(block.parentElement!==paper||blank(block))continue;for(const side of ["previousElementSibling","nextElementSibling"])while(blank(block[side])){block[side].remove();removed++}}return removed}
function ze(n,r,i){''')
rep('let E=e(`form`,{class:`writer-bands-form`,oninput:b,onsubmit:e=>{e.preventDefault();let t=y()','let blanks=e("input",{type:"checkbox","aria-label":"Angrenzende Leerabsätze entfernen"});let E=e(`form`,{class:`writer-bands-form`,oninput:b,onsubmit:e=>{e.preventDefault();let t=y()')
rep('n.close(),(t.length||i||c)&&R(r,a,e=>{g(e,t)','n.close(),(t.length||i||c)&&R(r,a,e=>{g(e,t)')
rep('delete e.dataset.writerPagination})}},e(`div`,{class:`writer-font-tabs`},C,w),x,S,v,','delete e.dataset.writerPagination});if(blanks.checked){const count=alpReplaceAdjacentBlanks(o,r);if(count){r.dispatchEvent(new Event("input",{bubbles:true}));n.notice(count+" Leerabsätze entfernt.")}}}},e(`div`,{class:`writer-font-tabs`},C,w),x,e("label",{},blanks,"Angrenzende Leerabsätze entfernen"),S,v,')
# Keep a paragraph format transfer from accidentally using a previously clicked image.
rep('r.addEventListener(`pointerup`,w),r.addEventListener(`keydown`','r.addEventListener(`pointerup`,w),r.addEventListener("click",ev=>{if(S?.image&&ev.target.closest?.("img"))w(ev)}),r.addEventListener(`keydown`')
# Original designs. Every visual is editable text or native table cells, with inline format that survives sanitization.
def p(t,size=11,color='#273647',weight='normal',top=0,bottom=5,align='left',extra=''):
 return f'<p style="font-family:Calibri;font-size:{size}pt;color:{color};font-weight:{weight};margin-top:{top}pt;margin-bottom:{bottom}pt;text-align:{align};line-height:1.15;{extra}">{t}</p>'
def label(t,accent='#256876',top=13):
 return p(t.upper(),10,accent,'bold',top,5,extra=f'border-bottom:1pt solid {accent}')
def entry(title,meta,body='',accent='#52677b'):
 return p(title,12,'#273647','bold',6,2)+p(meta,10,accent,'normal',0,4)+(p(body,11,'#273647','normal',0,7) if body else '')
def cell(body,w,bg='#ffffff',cspan=1,border=None):
 return f'<td colspan="{cspan}" style="width:{w}cm;background-color:{bg};border:1px solid {border or bg};vertical-align:top">{body}</td>'
def table(rows):
 return '<table><tbody>'+''.join('<tr>'+''.join(row)+'</tr>' for row in rows)+'</tbody></table>'
def bar(title,subtitle,accent,subcolor='#e5eef5'):
 return table([[cell(p(title,28,'#ffffff','bold',8,3)+p(subtitle,12,subcolor,'normal',0,8),17,accent)]])
def section(title,body,accent='#256876'):
 return label(title,accent)+p(body)
def work(accent):
 return label('Berufserfahrung',accent)+entry('Aktuelle Position','MM/JJJJ – heute · Unternehmen, Ort','• Verantwortungsbereich und konkrete Erfolge<br>• Projekte, Aufgaben und Ergebnisse',accent)+entry('Frühere Position','MM/JJJJ – MM/JJJJ · Unternehmen, Ort','• Tätigkeit und erworbene Fähigkeiten',accent)+label('Ausbildung',accent)+entry('Ausbildung / Abschluss','JJJJ – JJJJ · Schule / Hochschule','Schwerpunkt oder Qualifikation',accent)
contact='Straße, PLZ Ort<br>+43 000 000000<br>name@beispiel.at'
side=lambda title,body: p(title.upper(),10,'#24576a','bold',14,3)+p(body,10,'#263f4c','normal',0,6)
modern=bar('Vorname Nachname','BERUFSBEZEICHNUNG  ·  KOMPETENZPROFIL','#13495c')+table([[cell(side('Kontakt',contact)+side('Kompetenzen','Projektorganisation<br>Kommunikation<br>MS Office / IT')+side('Sprachen','Deutsch · Muttersprache<br>Englisch · B2')+side('Weiterbildung','Kurs / Zertifikat<br>JJJJ')+side('Interessen','Interessen und Engagement'),5.1,'#e7f1f3'),cell(section('Kurzprofil','Zwei bis drei Sätze zu Erfahrung, Stärken und beruflichem Ziel.','#19727d')+work('#19727d')+label('Weitere Qualifikationen','#19727d')+p('Zertifikate, Führerschein oder Ehrenamt'),11.9)]])
classic=p('Vorname Nachname',29,'#142d4b','bold',8,4)+p('BERUFSBEZEICHNUNG',12,'#416583','bold',0,5)+p('Ort  ·  Telefon  ·  E-Mail',10,'#536675',bottom=12,extra='border-bottom:2pt solid #416583')+section('Profil','Beschreiben Sie Ihr berufliches Profil und Ihre wichtigsten Qualifikationen.','#416583')+work('#416583')+section('Fachkenntnisse','IT · Sprachen · Zertifikate','#416583')
elegant=p('Vorname Nachname',30,'#332e2b','bold',4,4,'center')+p('Berufsbezeichnung / Fachgebiet',13,'#976c44','normal',0,7,'center')+p('Ort  ·  Telefon  ·  E-Mail',10,'#63544a',align='center',extra='border-bottom:2pt solid #b38b62')+section('Berufliches Profil','Kurze Vorstellung mit fachlichem Schwerpunkt und Ziel.','#976c44')+work('#976c44')+section('Kenntnisse & Weiterbildung','Sprachen · Software · Auszeichnungen','#976c44')
compact=bar('Vorname Nachname','BERUFSEINSTIEG  ·  AUS- UND WEITERBILDUNG','#355c95')+p('Ort  ·  Telefon  ·  E-Mail',10,'#355c95',top=10)+section('Über mich','Motivierte/r Berufseinsteiger/in mit Interesse an …','#355c95')+label('Ausbildung','#355c95')+entry('Schule / Lehre / Studium','JJJJ – JJJJ · Ort','Schwerpunkt, Abschluss')+label('Praktika und Projekte','#355c95')+entry('Praktikum / Schulprojekt','Zeitraum · Organisation','Aufgaben und Erfahrungen')+table([[cell(label('Kenntnisse','#355c95')+p('IT und Fachkenntnisse<br>Sprachen'),8.5,'#eef4ff'),cell(label('Engagement','#355c95')+p('Verein, Ehrenamt<br>Interessen'),8.5,'#f2f5f8')]])
executive=bar('Vorname Nachname','FÜHRUNG  ·  STRATEGIE  ·  ERFAHRUNG','#24374c')+p('Ort  ·  Telefon  ·  E-Mail',10,'#54697d',top=10)+section('Managementprofil','Führungserfahrung, Branche und strategische Schwerpunkte.','#344b65')+table([[cell(label('Erfolge','#344b65')+p('Projekt erfolgreich umgesetzt'),8.5,'#eaf0f6'),cell(label('Schwerpunkte','#344b65')+p('Teamführung · Strategie'),8.5,'#eaf0f6')]])+work('#344b65')+section('Weiterbildung','Studium · Zertifikate · Führungsprogramme','#344b65')
letter=p('FIRMENNAME',21,'#123c61','bold',4,3)+p('Straße  ·  PLZ Ort  ·  Telefon  ·  E-Mail',10,'#536a7d',extra='border-bottom:2pt solid #226297')+p('Empfänger/in<br>Unternehmen<br>Straße<br>PLZ Ort',11,top=22,bottom=16)+p('Ort, TT.MM.JJJJ',10,'#536a7d',align='right')+p('Betreff des Schreibens',15,'#123c61','bold',14,12)+p('Sehr geehrte Damen und Herren,')+p('Hier steht Ihr Anliegen. Formulieren Sie die wichtigsten Informationen klar und verständlich.')+p('Mit freundlichen Grüßen',top=16)+p('Vorname Nachname',weight='bold',top=14)
application=p('Vorname Nachname',26,'#164f63','bold',4,4)+p('Ort  ·  Telefon  ·  E-Mail',11,'#52677b',extra='border-bottom:2pt solid #16727d')+p('Ansprechpartner/in<br>Unternehmen<br>Adresse',11,top=20,bottom=12)+p('Ort, TT.MM.JJJJ',10,align='right')+p('Bewerbung als [Position]',16,'#164f63','bold',14,10)+p('Sehr geehrte Damen und Herren,')+p('Mit Interesse habe ich Ihre Stellenausschreibung gelesen. …')+p('Meine Erfahrung und meine Fähigkeiten passen zu dieser Aufgabe, weil …')+p('Ich freue mich auf ein persönliches Gespräch.',top=10)+p('Mit freundlichen Grüßen',top=14)+p('Vorname Nachname',weight='bold',top=12)
invoice=bar('RECHNUNG','Firmenname  ·  Rechnungsnummer','#244b70')+table([[cell(label('Rechnung an','#244b70')+p('Kundin / Kunde<br>Straße<br>PLZ Ort'),8.5),cell(label('Rechnungsdaten','#244b70')+p('Datum: TT.MM.JJJJ<br>Leistungsdatum: …<br>Fällig: TT.MM.JJJJ'),8.5,'#ecf2f7')]])+label('Leistungen','#244b70')+table([[cell(p(x,10,'#ffffff','bold'),w,'#244b70') for x,w in [('Pos.',1.4),('Beschreibung',8.4),('Menge',2.2),('Betrag',5)]],[cell(p(x),w,'#f0f4f8') for x,w in [('1',1.4),('Leistung',8.4),('1',2.2),('€ 0,00',5)]],[cell(p(x),w) for x,w in [('',1.4),('Netto / USt',8.4),('',2.2),('€ 0,00',5)]],[cell(p(x,11,'#ffffff','bold'),w,'#244b70') for x,w in [('',1.4),('Gesamt',8.4),('',2.2),('€ 0,00',5)]]])+section('Zahlungsinformationen','IBAN · Zahlungsziel · Verwendungszweck','#244b70')+p('Firmenanschrift · UID (falls erforderlich)',9,'#536675',top=10)
report=bar('PROJEKTBERICHT','PROJEKTNAME  /  ZEITRAUM','#325d6e')+table([[cell(label('Verantwortlich','#325d6e')+p('Name · Team'),8.5,'#eef5f7'),cell(label('Stand','#325d6e')+p('Datum · Version'),8.5,'#eef5f7')]])+section('Zusammenfassung','Ziele, wesentliche Erkenntnisse und Status.','#325d6e')+section('Ausgangslage','Hintergrund, Anforderungen und Umfang.','#325d6e')+section('Ergebnisse','Ergebnis, Kennzahlen und Erkenntnisse.','#325d6e')+section('Nächste Schritte','Maßnahmen und Verantwortlichkeiten.','#325d6e')
offer=bar('ANGEBOT','Angebotsnummer  ·  Datum  ·  Gültigkeit','#275d62')+p('An: Kundin / Kunde',top=14)+label('Leistungsübersicht','#275d62')+table([[cell(p(x,10,'#ffffff','bold'),w,'#275d62') for x,w in [('Leistung',9),('Menge',3),('Preis',5)]],[cell(p(x),w,'#eef6f5') for x,w in [('Beschreibung',9),('1',3),('€ 0,00',5)]],[cell(p(x,11,'#275d62','bold'),w) for x,w in [('Gesamt',9),('',3),('€ 0,00',5)]]])+section('Konditionen','Zahlungs- und Lieferbedingungen.','#275d62')+section('Kontakt','Name · Telefonnummer · E-Mail','#275d62')
newsletter=bar('VEREINSNACHRICHTEN','AUSGABE 01  ·  MONAT / JAHR','#214d79')+p('Aktuelles aus unserem Verein',24,'#214d79','bold',10,8)+table([[cell(label('Titelgeschichte','#214d79')+p('Ein wichtiger Beitrag aus dem Vereinsleben. Ergänzen Sie hier den Text und weitere Informationen.')+label('Rückblick','#214d79')+p('Bericht zu den letzten Aktivitäten.'),11),cell(label('Termine','#214d79')+p('TT.MM. – Veranstaltung<br>TT.MM. – Treffen')+label('Kontakt','#214d79')+p('Ansprechperson<br>E-Mail'),6,'#e9f0f7')]])+p('Weitere Informationen auf unserer Vereinsseite.',10,'#536675',top=12)
new={'Lebenslauf':classic,'Lebenslauf – Modern':modern,'Bewerbung':application,'Brief':letter,'Geschäftsbrief':letter,'Rechnung – Textdokument':invoice,'Bericht':report,'Angebot':offer,'Vereinsnewsletter':newsletter,'Newsletter':newsletter}
# Replace existing Writer entries without mutating a saved document. Keep application-specific templates intact.
data=json.dumps(new,ensure_ascii=False,separators=(',',':'))
more=json.dumps([[name,'writer',{'html':body,'paperSize':'A4','orientation':'portrait','margins':{'top':2,'right':2,'bottom':2,'left':2}},'Bewerbung'] for name,body in [('Lebenslauf – Elegant',elegant),('Lebenslauf – Berufseinstieg',compact),('Lebenslauf – Führungskraft',executive)]],ensure_ascii=False,separators=(',',':'))
rep('function dr(full=false){','''const alpDesignedTemplates='''+data+''';for(const item of xn){if(item[1]==="writer"&&Object.hasOwn(alpDesignedTemplates,item[0]))item[2]={...item[2],html:alpDesignedTemplates[item[0]],paperSize:"A4",orientation:"portrait",margins:{top:2,right:2,bottom:2,left:2}}}xn.push(...'''+more+''');
function dr(full=false){''')
# Gallery samples use the same physical page width/margins as their actual document. Make the preview larger without changing the ribbon.
css.write_text(css.read_text()+'''
.alp-template-gallery{grid-template-columns:repeat(auto-fill,minmax(172px,1fr))}
.alp-template-sample{height:218px;background:#e6edf2}
.alp-template-mini{top:9px;transform:translateX(-50%) scale(.18);padding:20mm}
.alp-template-mini table{border-collapse:collapse;table-layout:fixed;width:auto;max-width:100%}
.alp-template-mini td,.alp-template-mini th{padding:5px 8px;box-sizing:border-box;overflow-wrap:break-word}
.alp-template-card .template-paper{height:218px}
''')
s=s.replace('`0.1.70`','`0.1.71`').replace('"Version 0.1.70"','"Version 0.1.71"');js.write_text(s)
renames={p.name:p.name.replace('-0170.','-0171.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-templates-0171-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
