import sys,re,hashlib
from pathlib import Path
root=Path(sys.argv[1]); assets=root/'assets'; js=next(assets.glob('index-*-0165.js')); css=next(assets.glob('index-*-0165.css')); sw=root/'sw.js'; html=root/'index.html'
s=js.read_text(); a=s.index('function alpPreparePrint(){'); b=s.index('function Gt()',a)
s=s[:a]+r'''function alpNativePrintRules(data,name){
 const [w,h]=alpPaperDims(data),base={normal:1.4,narrow:.8,wide:2.4}[data.margin]||1.4;
 const margin=Object.fromEntries(["top","right","bottom","left"].map(side=>[side,typeof data.margins?.[side]==="number"&&data.margins[side]>=0&&data.margins[side]<=8?data.margins[side]:base]));
 const quote=value=>'"'+[...String(value||"")].map(char=>"\\"+char.codePointAt(0).toString(16)+" ").join("")+'"';
 const header=alpHeaderSettings(data),footer=Array.isArray(data.alpFooterZones)?alpFooterValues(data,""):null;
 const combine=(text,pagenum)=>[text?quote(text):"",pagenum?"counter(page)":""].filter(Boolean).join(' " " ')||"none";
 let boxes="";
 for(const [index,side] of ["left","center","right"].entries()){
  const top=combine(header.align===side?data.header:"",data.alpHeaderNumber===side);
  const bottom=combine(footer?footer[index]:side==="left"?[data.footer,data.alpFooterAuthor?data.alpProperties?.author:""] .filter(Boolean).join(" · "):"",footer?data.alpFooterZones[index]?.field==="page":data.alpPageNumber===side);
  boxes+="@top-"+side+"{content:"+top+";font:"+(header.italic?"italic ":"")+(header.bold?"bold ":"")+header.size+"pt Arial;color:"+header.color+";vertical-align:middle;white-space:pre-wrap;"+(header.border&&top!=="none"?"border-bottom:"+header.borderWeight+"pt solid "+header.borderColor+";":"")+"}";
  boxes+="@bottom-"+side+"{content:"+bottom+";font:9pt Arial;color:#334155;vertical-align:middle;white-space:pre-wrap;}";
 }
 return "@page "+name+"{size:"+w+"cm "+h+"cm;margin:"+[margin.top,margin.right,margin.bottom,margin.left].map(x=>x+"cm").join(" ")+";"+boxes+"}";
}
function alpPreparePrint(){if(document.querySelector(".alp-merge-print"))return;
 document.querySelectorAll(".alp-print-root").forEach(node=>node.remove());
 let rules=document.getElementById("alp-native-print-rules");if(!rules){rules=document.createElement("style");rules.id="alp-native-print-rules";document.head.append(rules)}
 const sheet=e("section",{class:"alp-print-root alp-native-print","aria-hidden":"true"});
 const sections=alpPDFSections(M,G(i.innerHTML));rules.textContent=sections.map((section,index)=>alpNativePrintRules(section.data,"alpwriter"+index)).join("\n");
 for(const [index,section] of sections.entries()){
  const copy=i.cloneNode(false);copy.innerHTML=section.html;alpRenderNotes(copy);alpRefreshFields(copy);alpLayoutPaper(copy,section.data);copy.style.removeProperty("--alp-flow-min-height");
  for(const node of copy.querySelectorAll("[data-alp-flow-shift]")){node.removeAttribute("data-alp-flow-shift");node.style.removeProperty("--alp-flow-base");node.style.removeProperty("--alp-flow-shift")}
  for(const attr of ["contenteditable","role","data-placeholder","aria-label","data-alp-grid","data-marks","id"])copy.removeAttribute(attr);
  copy.classList.add("alp-print-content","alp-native-content");copy.style.setProperty("page","alpwriter"+index,"important");
  if(index)copy.style.breakBefore="page";alpApplyHyphens(copy,section.data,true);sheet.append(copy);
 }
 if(M.alpWatermark)sheet.dataset.alpWatermark=String(M.alpWatermark).slice(0,80);
 document.body.append(sheet);
 // Recalculate tab stops at actual print width, independent of editor zoom.
 sheet.classList.add("alp-print-measuring");for(const [index,copy] of [...sheet.children].entries()){
  const data=sections[index].data,[width]=alpPaperDims(data),base={normal:1.4,narrow:.8,wide:2.4}[data.margin]||1.4;
  copy.style.setProperty("--alp-print-width",Math.max(1,width-(data.margins?.left??base)-(data.margins?.right??base))+"cm");alpTabPositions(copy);
 }sheet.classList.remove("alp-print-measuring");
}
'''+s[b:]
css.write_text(css.read_text()+'''
@media screen {
 .alp-print-root.alp-print-measuring{display:block;position:fixed;left:-20000px;top:0;visibility:hidden;pointer-events:none}
 .alp-print-measuring .alp-native-content{width:var(--alp-print-width,18.2cm)!important;max-width:none!important;margin:0!important;padding:0!important;zoom:1!important;box-sizing:border-box}
}
@media print {
 .alp-print-root.alp-native-print{width:auto!important;padding:0!important;margin:0!important;overflow:visible!important;page:auto!important}
 .alp-print-root.alp-native-print .alp-native-content{width:auto!important;max-width:none!important;padding:0!important;margin:0!important;min-height:0!important;height:auto!important;position:static!important;transform:none!important;zoom:1!important;box-sizing:border-box!important;overflow:visible!important}
 .alp-native-content p,.alp-native-content li{orphans:2;widows:2}
 .alp-native-content [data-page-break]{height:0!important;margin:0!important;padding:0!important;border:0!important;break-after:page}
 .alp-native-content tr{break-inside:avoid-page}
}
''')
s=s.replace('`0.1.65`','`0.1.66`').replace('"Version 0.1.65"','"Version 0.1.66"');js.write_text(s)
renames={p.name:p.name.replace('-0165.','-0166.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
v=sw.read_text();v=re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-print-0166-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],v);sw.write_text(v)
