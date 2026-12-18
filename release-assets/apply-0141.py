from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0140.js'));css=next(assets.glob('index-*-0140.css'));docx=next(assets.glob('writer-docx-*-0140.js'));sw=root/'sw.js';html=root/'index.html';s=js.read_text();d=docx.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
def dr(a,b):
 global d
 assert d.count(a)==1,(a,d.count(a))
 d=d.replace(a,b)
# Cell border style and scope.
rep('const align=e("select",{"aria-label":"Vertikale Ausrichtung"}', '''const borderStyle=e("select",{"aria-label":"Rahmenart"},...[["solid","Durchgezogen"],["dashed","Gestrichelt"],["dotted","Gepunktet"],["double","Doppelt"],["none","Kein Rahmen"]].map(([value,label])=>e("option",{value,selected:value===(cell.style.borderStyle||"solid")},label)));const align=e("select",{"aria-label":"Vertikale Ausrichtung"}''')
rep('target.style.border=weight.valueAsNumber+"px solid "+border.value','target.style.border=borderStyle.value==="none"?"0px solid "+border.value:weight.valueAsNumber+"px "+borderStyle.value+" "+border.value')
rep('e("label",{},"Rahmenstärke (px)",weight),e("label",{},"Vertikale Ausrichtung",align)','e("label",{},"Rahmenstärke (px)",weight),e("label",{},"Rahmenart",borderStyle),e("label",{},"Vertikale Ausrichtung",align)')
# Formula field export and manual refresh for all table formulas.
rep('function alpCellContext(){\n const table=alpSelectedTable();if(!table)return null;const range=V(),node=range.startContainer.nodeType===1?range.startContainer:range.startContainer.parentElement,cell=node.closest("td,th");if(!cell)return null;', '''function alpCellContext(target){const table=target?.closest("table")||alpSelectedTable();if(!table)return null;let cell=target;if(!cell){const range=V();if(!range)return null;const node=range.startContainer.nodeType===1?range.startContainer:range.startContainer.parentElement;cell=node.closest("td,th")}if(!cell)return null;''')
rep('function alpTableFormula(){', '''function alpRefreshFormulas(){const cells=[...i.querySelectorAll("td[data-alp-formula],th[data-alp-formula]")],values=cells.map(cell=>[cell,alpTableFormulaValue(alpCellContext(cell),cell.dataset.alpFormula)]);for(const [cell,value] of values)if(value!==null)cell.textContent=String(Math.round(value*1e8)/1e8);if(values.length)i.dispatchEvent(new Event("input"));r.notice(values.length?values.length+" Tabellenformeln aktualisiert.":"Keine Tabellenformeln im Dokument.")}
function alpTableFormula(){''')
rep('Zum Aktualisieren Formel erneut bestätigen.','Mit „Formeln aktualisieren“ werden alle Tabellenformeln neu berechnet.')
rep('alpButton("Tabellenformel","∑",alpTableFormula))','alpButton("Tabellenformel","∑",alpTableFormula),alpButton("Formeln aktualisieren","↻",alpRefreshFormulas))')
dr('let n=await b_(e,t);r.push(new Ws({children:n.length?n:[new Vo(``)]','let n=/^=(SUM|AVERAGE|MIN|MAX|COUNT)\\((ABOVE|BELOW|LEFT|RIGHT|[A-Z]{1,2}[1-9][0-9]{0,2}:[A-Z]{1,2}[1-9][0-9]{0,2})\\)$/i.test(e.dataset.alpFormula||"")?[new Vo({children:alpFieldRuns(e.dataset.alpFormula,e.textContent.trim(),{})})]:await b_(e,t);r.push(new Ws({children:n.length?n:[new Vo(``)]')
dr('r.length&&e.push(new fc({children:r}))','r.length&&e.push(new fc({children:r,tableHeader:[...n.cells].every(cell=>cell.tagName==="TH")}))')
# Preserve border style and formula fields from source XML.
dr('if(top&&/^[0-9a-f]{6}$/i.test(attr(top,"color")||""))cell.style.border=(Number(attr(top,"sz"))/6||1)+"px solid #"+attr(top,"color");','''if(top){const color=/^[0-9a-f]{6}$/i.test(attr(top,"color")||"")?attr(top,"color"):"000000",kind=attr(top);cell.style.border=["nil","none"].includes(kind)?"0px solid #"+color:(Number(attr(top,"sz"))/6||1)+"px "+({single:"solid",dashed:"dashed",dashSmallGap:"dashed",dotted:"dotted",double:"double"}[kind]||"solid")+" #"+color}const formula=l_(cells[ci],"instrText").map(n=>n.textContent).join("").trim()||l_(cells[ci],"fldSimple")[0]?.getAttributeNS(i_,"instr")?.trim()||"";if(/^=(SUM|AVERAGE|MIN|MAX|COUNT)\\((ABOVE|BELOW|LEFT|RIGHT|[A-Z]{1,2}[1-9][0-9]{0,2}:[A-Z]{1,2}[1-9][0-9]{0,2})\\)$/i.test(formula)){cell.dataset.alpFormula=formula.toUpperCase();const cached=l_(cells[ci],"t").map(n=>n.textContent).join("").trim();if(cached)cell.textContent=cached}''')
s=s.replace('`0.1.40`','`0.1.41`').replace('"Version 0.1.40"','"Version 0.1.41"');js.write_text(s);docx.write_text(d)
renames={p.name:p.name.replace('-0140.','-0141.') for p in (js,css,docx)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,docx):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0141-"+hashlib.sha256((s+d).encode()).hexdigest()[:10]+m[2],sw.read_text()))
