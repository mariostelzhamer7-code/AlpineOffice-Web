import sys,re,hashlib
from pathlib import Path
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0183.js'));css=next(assets.glob('index-*-0183.css'));odt=assets/'odt-0175.js';sw=root/'sw.js';html=root/'index.html';s=js.read_text();o=odt.read_text()
a=o.index('if(tag==="TABLE"){let rows=""');b=o.index('\n if(tag==="OL"',a)
# Native ODF requires a column model even when HTML omits <colgroup>.
# Map each HTML cell into a rectangular logical grid, including covered vertical cells.
o=o[:a]+'''if(tag==="TABLE"){
 const tableRows=[...n.rows],grid=[],widths=[],occupied=[];let columns=0;
 for(let ri=0;ri<tableRows.length;ri++){const row=tableRows[ri],slots=[];let col=0;
  const cover=()=>{while((occupied[col]||0)>ri){slots[col++]='<table:covered-table-cell/>'}};
  for(const cell of row.cells){cover();const cs=Math.max(1,cell.colSpan||1),rs=Math.max(1,Math.min(tableRows.length-ri,cell.rowSpan===0?tableRows.length-ri:cell.rowSpan||1));
   if(col+cs>250)throw Error("ODT-Export unterstützt Tabellen mit bis zu 250 Spalten.");
   let body=blocks(cell)||"<text:p/>";const width=cm(cell.style.width);
   if(cs===1&&Number.isFinite(width)&&width>0&&!widths[col])widths[col]=width;
   slots[col]='<table:table-cell'+named(style(cell,"table-cell"),"table")+asAttr("table:number-columns-spanned",cs>1?cs:"")+asAttr("table:number-rows-spanned",rs>1?rs:"")+'>'+body+'</table:table-cell>';
   for(let j=0;j<cs;j++){if(j)slots[col+j]='<table:covered-table-cell/>';if(rs>1)occupied[col+j]=ri+rs}
   col+=cs;
  }
  cover();for(let j=col;j<occupied.length;j++)if(occupied[j]>ri)slots[j]='<table:covered-table-cell/>';
  columns=Math.max(columns,slots.length);grid.push(slots)
 }
 if(!columns)return "<text:p/>";
 const tableName="AlpTable"+(++serial);let tableStyle="",columnXML="";
 const identified=Array.from({length:columns},(_,k)=>widths[k]||0);
 if(identified.every(v=>v>0)){
  const total=identified.reduce((a,b)=>a+b,0);tableStyle=tableName;styles.push('<style:style style:name="'+tableStyle+'" style:family="table"><style:table-properties style:width="'+total.toFixed(3)+'cm" table:align="left"/></style:style>');
  for(const [k,v] of identified.entries()){const name=tableName+"Col"+(k+1);styles.push('<style:style style:name="'+name+'" style:family="table-column"><style:table-column-properties style:column-width="'+v.toFixed(3)+'cm"/></style:style>');columnXML+='<table:table-column table:style-name="'+name+'"/>'}
 }else columnXML='<table:table-column'+asAttr("table:number-columns-repeated",columns>1?columns:"")+'/>';
 const rows=grid.map(slots=>'<table:table-row>'+Array.from({length:columns},(_,k)=>slots[k]||'<table:table-cell><text:p/></table:table-cell>').join("")+'</table:table-row>').join("");
 return '<table:table table:name="'+tableName+'"'+asAttr("table:style-name",tableStyle)+'>'+columnXML+rows+'</table:table>'}
''' +o[b:]
odt.write_text(o)
s=s.replace('`0.1.83`','`0.1.84`').replace('"Version 0.1.83"','"Version 0.1.84"');js.write_text(s)
renames={js.name:js.name.replace('-0183.','-0184.'),css.name:css.name.replace('-0183.','-0184.'),odt.name:'odt-0184.js'}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[sw,html]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css,odt):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-odt-0184-"+hashlib.sha256((s+o).encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
