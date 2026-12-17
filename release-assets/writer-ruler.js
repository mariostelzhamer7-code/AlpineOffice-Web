function he(){
  const data=r.doc.data, width=alpPaperDims(data)[0];
  const base={normal:1.4,narrow:.8,wide:2.4}[data.margin]||1.4;
  const margins=Mt(data.margins)?{...data.margins}:{top:base,right:base,bottom:base,left:base};
  P.style.setProperty("--cm",100/width+"%");
  P.style.setProperty("--alp-paper-width",width+"cm");
  P.style.setProperty("--margin-left-percent",margins.left/width*100+"%");
  P.style.setProperty("--margin-right-percent",margins.right/width*100+"%");
  P.replaceChildren(...Array.from({length:Math.floor(width)+1},(_,n)=>e("span",{style:"inset-inline-start:"+n/width*100+"%"},String(n))));
  const maxMargin=side=>Math.min(8,width-margins[side==="left"?"right":"left"]-3);
  const clamp=(side,value)=>Math.round(Math.max(0,Math.min(maxMargin(side),value))*10)/10;
  function save(side,value){
    margins[side]=clamp(side,value);
    data.margins={...margins};
    j();he();r.change();
  }
  for(const side of ["left","right"]){
    const label=side==="left"?"Linker Seitenrand":"Rechter Seitenrand";
    const position=value=>(side==="left"?value:width-value)/width*100+"%";
    const handle=e("button",{type:"button",class:"alp-ruler-handle "+side,role:"slider","aria-label":h(label),"aria-valuemin":0,"aria-valuemax":maxMargin(side),"aria-valuenow":margins[side],"aria-valuetext":margins[side]+" cm",title:h(label)+" "+margins[side]+" cm",style:"left:"+position(margins[side])});
    handle.addEventListener("keydown",ev=>{
      if(!["ArrowLeft","ArrowRight","Home","End"].includes(ev.key))return;
      ev.preventDefault();
      const direction=(ev.key==="ArrowRight"?1:-1)*(side==="left"?1:-1);
      const current=ev.key==="Home"?0:ev.key==="End"?maxMargin(side):margins[side]+direction*.1;
      save(side,current);P.querySelector(".alp-ruler-handle."+side)?.focus({preventScroll:true});
    });
    let moving=false,value=margins[side];
    handle.addEventListener("pointerdown",ev=>{ev.preventDefault();moving=true;handle.setPointerCapture(ev.pointerId)});
    handle.addEventListener("pointermove",ev=>{if(!moving)return;const rect=P.getBoundingClientRect();const cm=(ev.clientX-rect.left)/rect.width*width;value=clamp(side,side==="left"?cm:width-cm);handle.style.left=position(value);handle.setAttribute("aria-valuenow",String(value))});
    handle.addEventListener("pointerup",()=>{if(moving){moving=false;save(side,value)}});
    handle.addEventListener("pointercancel",()=>{moving=false;handle.style.left=position(margins[side])});
    P.append(handle);
  }
}
