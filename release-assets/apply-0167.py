import sys,re,hashlib
from pathlib import Path
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0166.js'));css=next(assets.glob('index-*-0166.css'));sw=root/'sw.js';html=root/'index.html'
s=js.read_text(); a=s.index('function alpNativePrintRules(');b=s.index('function Gt()',a)
s=s[:a]+r'''function alpPhysicalMargins(data){
 const base={normal:1.4,narrow:.8,wide:2.4}[data.margin]||1.4;
 return Object.fromEntries(["top","right","bottom","left"].map(side=>[side,typeof data.margins?.[side]==="number"&&data.margins[side]>=0&&data.margins[side]<=8?data.margins[side]:base]));
}
function alpPhysicalNumbers(data,margins){
 const head=["left","center","right"].includes(data.alpHeaderNumber),foot=Array.isArray(data.alpFooterZones)?data.alpFooterZones.some(x=>x?.field==="page"):["left","center","right"].includes(data.alpPageNumber);
 return {top:head?Math.min(.8,margins.top):0,bottom:foot?Math.min(.8,margins.bottom):0};
}
function alpNativePrintRules(data,name){
 const [w,h]=alpPaperDims(data),margin=alpPhysicalMargins(data),num=alpPhysicalNumbers(data,margin),header=alpHeaderSettings(data);
 const quote=value=>'"'+[...String(value||"")].map(char=>"\\"+char.codePointAt(0).toString(16)+" ").join("")+'"';
 let boxes="";
 for(const [index,side] of ["left","center","right"].entries()){
  const top=num.top&&data.alpHeaderNumber===side,zone=data.alpFooterZones?.[index],bottom=num.bottom&&(Array.isArray(data.alpFooterZones)?zone?.field==="page":data.alpPageNumber===side);
  const pos="padding-left:"+(side==="left"?margin.left:0)+"cm;padding-right:"+(side==="right"?margin.right:0)+"cm;";
  boxes+="@top-"+side+"{content:"+(top?"counter(page)":"none")+";font:"+header.size+"pt Arial;"+pos+"}";
  boxes+="@bottom-"+side+"{content:"+(bottom?(zone?.text?quote(zone.text)+' " " ':"")+"counter(page)":"none")+";font:9pt Arial;"+pos+"}";
 }
 return "@page "+name+"{size:"+w+"cm "+h+"cm;margin:"+num.top+"cm 0 "+num.bottom+"cm 0;"+boxes+"}";
}
function alpPreparePrint(){if(document.querySelector(".alp-merge-print"))return;
 document.querySelectorAll(".alp-print-root").forEach(node=>node.remove());
 let rules=document.getElementById("alp-native-print-rules");if(!rules){rules=document.createElement("style");rules.id="alp-native-print-rules";document.head.append(rules)}
 const sheet=e("section",{class:"alp-print-root alp-native-print","aria-hidden":"true"});
 const sections=alpPDFSections(M,G(i.innerHTML));
 rules.textContent=alpNativePrintRules(sections[0].data,"")+"\n"+sections.map((section,index)=>alpNativePrintRules(section.data,"alpwriter"+index)).join("\n");
 for(const [index,section] of sections.entries()){
  const data=section.data,margin=alpPhysicalMargins(data),num=alpPhysicalNumbers(data,margin),[w,h]=alpPaperDims(data);
  const copy=i.cloneNode(false);copy.innerHTML=section.html;alpRenderNotes(copy);alpRefreshFields(copy);alpLayoutPaper(copy,data);copy.style.removeProperty("--alp-flow-min-height");
  for(const node of copy.querySelectorAll("[data-alp-flow-shift]")){node.removeAttribute("data-alp-flow-shift");node.style.removeProperty("--alp-flow-base");node.style.removeProperty("--alp-flow-shift")}
  for(const attr of ["contenteditable","role","data-placeholder","aria-label","data-alp-grid","data-marks","id"])copy.removeAttribute(attr);
  copy.classList.add("alp-print-content","alp-native-content");copy.style.setProperty("page","alpwriter"+index,"important");
  alpApplyHyphens(copy,data,true);
  const page=e("section",{class:"alp-physical-sheet",style:"--alp-print-width:"+w+"cm;--alp-print-content-width:"+Math.max(1,w-margin.left-margin.right)+"cm;--alp-print-height:"+Math.max(1,h-num.top-num.bottom-.02)+"cm;--alp-print-top:"+Math.max(0,margin.top-num.top)+"cm;--alp-print-bottom:"+Math.max(0,margin.bottom-num.bottom)+"cm;--alp-print-left:"+margin.left+"cm;--alp-print-right:"+margin.right+"cm"});
  page.style.setProperty("page","alpwriter"+index,"important");if(index)page.style.breakBefore="page";
  const head=alpHeaderBand({...data,alpHeaderNumber:""},1);
  let foot=null;if(Array.isArray(data.alpFooterZones)){
   const values=alpFooterValues(data,"");foot=e("div",{class:"alp-footer-zones"},...["left","center","right"].map((side,n)=>e("span",{style:"text-align:"+side},data.alpFooterZones[n]?.field==="page"?"":values[n])));
  }else if(data.footer||data.alpFooterAuthor)foot=e("div",{class:"alp-print-band"},[data.footer,data.alpFooterAuthor?data.alpProperties?.author:""].filter(Boolean).join(" · "));
  const band=(tag,side,content)=>e(tag,{},e("tr",{},e("td",{class:"alp-physical-"+side},content||null)));
  const table=e("table",{class:"alp-print-table alp-physical-table"},band("thead","top",head),e("tbody",{},e("tr",{},e("td",{},copy))),band("tfoot","bottom",foot));
  table.style.setProperty("page","alpwriter"+index,"important");page.append(table);if(data.designPageColor)page.style.backgroundColor=copy.style.backgroundColor;
  sheet.append(page);
 }
 if(M.alpWatermark)sheet.dataset.alpWatermark=String(M.alpWatermark).slice(0,80);
 document.body.append(sheet);
 sheet.classList.add("alp-print-measuring");for(const copy of sheet.querySelectorAll(".alp-native-content"))alpTabPositions(copy);sheet.classList.remove("alp-print-measuring");
}
'''+s[b:]
# A bare @page rule has no name; never rely on CSS named pages to apply margins.
css.write_text(css.read_text()+'''
@media screen {
 .alp-print-measuring .alp-physical-sheet{box-sizing:border-box;width:var(--alp-print-width);padding:0 var(--alp-print-right) 0 var(--alp-print-left)}
 .alp-print-measuring .alp-physical-table{box-sizing:border-box;border-collapse:collapse;table-layout:fixed;width:100%;margin:0;padding:0;border:0}
 .alp-print-measuring .alp-physical-table> :is(thead,tbody,tfoot)>tr>td{padding:0;border:0}
 .alp-print-measuring .alp-physical-sheet .alp-native-content{width:var(--alp-print-content-width)!important;max-width:none!important;margin:0!important;padding:0!important}
}
@media print {
 .alp-print-root.alp-native-print{width:100%!important;padding:0!important;margin:0!important;overflow:visible!important}
 .alp-physical-sheet{box-sizing:border-box!important;width:100%!important;margin:0!important;padding:0 var(--alp-print-right) 0 var(--alp-print-left)!important;overflow:visible!important}
 .alp-physical-table{box-sizing:border-box!important;width:100%!important;height:var(--alp-print-height);border:0!important;border-spacing:0!important;border-collapse:collapse!important;table-layout:fixed!important;margin:0!important;padding:0!important}
 .alp-physical-table>thead{display:table-header-group}
 .alp-physical-table>tfoot{display:table-footer-group}
 .alp-physical-table> :is(thead,tbody,tfoot)>tr>td{padding:0!important;border:0!important;vertical-align:top!important}
 .alp-physical-table>thead>tr>td.alp-physical-top{height:var(--alp-print-top);vertical-align:middle!important}
 .alp-physical-table>tfoot>tr>td.alp-physical-bottom{height:var(--alp-print-bottom);vertical-align:middle!important}
 .alp-physical-table>tbody>tr{break-inside:auto!important}
 .alp-physical-table>tbody>tr>td{height:auto}
 .alp-physical-table .alp-native-content{width:100%!important;padding:0!important;box-sizing:border-box!important}
 .alp-physical-table .alp-footer-zones{font:9pt Arial,sans-serif}
}
''')
# Ensure the application uses the same physical ruler when printing as at edit time.
s=s.replace('`0.1.66`','`0.1.67`').replace('"Version 0.1.66"','"Version 0.1.67"');js.write_text(s)
renames={p.name:p.name.replace('-0166.','-0167.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-print-0167-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
