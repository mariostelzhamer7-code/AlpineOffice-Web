function alpPaperDims(data){
  const formats={A4:[21,29.7],A5:[14.8,21],Letter:[21.59,27.94],Legal:[21.59,35.56]};
  const size=formats[data.paperSize]||formats.A4;
  return data.orientation==="landscape"?[size[1],size[0]]:size;
}
function alpLayoutPaper(paper,data){
  const [width,height]=alpPaperDims(data);
  paper.style.setProperty("--alp-paper-width",width+"cm");
  paper.style.setProperty("--alp-paper-height",height+"cm");
  paper.classList.add("alp-layout-paper");
  const base={normal:1.4,narrow:.8,wide:2.4}[data.margin]||1.4;
  for(const side of ["top","right","bottom","left"]){
    const value=typeof data.margins?.[side]==="number"&&data.margins[side]>=0&&data.margins[side]<=8?data.margins[side]:base;
    paper.style.setProperty("--alp-margin-"+side,"min("+value+"cm, "+(value/width*100)+"%)");
  }
  paper.style.columnCount=[2,3].includes(data.paperColumns)?String(data.paperColumns):"auto";
  paper.style.columnGap="1cm";
  paper.style.page="writer-custom";
  paper.lang=typeof data.proofLanguage==="string"&&/^[a-z]{2}(-[A-Z]{2})?$/.test(data.proofLanguage)?data.proofLanguage:paper.lang||"de-AT";
}
