import {esc,renderPageImage} from './pdf-tools-0192.js';
const srgbICC="AAACTGxjbXMEQAAAbW50clJHQiBYWVogB+oADAAWABAAEAAgYWNzcEFQUEwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPbWAAEAAAAA0y1sY21zAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAALZGVzYwAAAQgAAAA2Y3BydAAAAUAAAABMd3RwdAAAAYwAAAAUY2hhZAAAAaAAAAAsclhZWgAAAcwAAAAUYlhZWgAAAeAAAAAUZ1hZWgAAAfQAAAAUclRSQwAAAggAAAAgZ1RSQwAAAggAAAAgYlRSQwAAAggAAAAgY2hybQAAAigAAAAkbWx1YwAAAAAAAAABAAAADGVuVVMAAAAaAAAAHABzAFIARwBCACAAYgB1AGkAbAB0AC0AaQBuAABtbHVjAAAAAAAAAAEAAAAMZW5VUwAAADAAAAAcAE4AbwAgAGMAbwBwAHkAcgBpAGcAaAB0ACwAIAB1AHMAZQAgAGYAcgBlAGUAbAB5WFlaIAAAAAAAAPbWAAEAAAAA0y1zZjMyAAAAAAABDEIAAAXe///zJQAAB5MAAP2Q///7of///aIAAAPcAADAblhZWiAAAAAAAABvoAAAOPUAAAOQWFlaIAAAAAAAACSfAAAPhAAAtsNYWVogAAAAAAAAYpcAALeHAAAY2XBhcmEAAAAAAAMAAAACZmYAAPKnAAANWQAAE9AAAApbY2hybQAAAAAAAwAAAACj1wAAVHsAAEzNAACZmgAAJmYAAA9c";
export async function archivePdfSearchable(pdf,lib,title,progress,{preserveText=true}={}){
 const out=await lib.PDFDocument.create({updateMetadata:false}),now=new Date(),date=now.toISOString(),name=lib.PDFName.of;
 out.setTitle(title);out.setCreator('AlpineOffice');out.setProducer('AlpineOffice');out.setCreationDate(now);out.setModificationDate(now);
 const id=lib.PDFHexString.of([...crypto.getRandomValues(new Uint8Array(16))].map(x=>x.toString(16).padStart(2,'0')).join(''));out.context.trailerInfo.ID=out.context.obj([id,id]);
 const icc=out.context.flateStream(Uint8Array.from(atob(srgbICC),c=>c.charCodeAt(0)),{N:3,Alternate:name('DeviceRGB')});
 const iccRef=out.context.register(icc),intent=out.context.obj({Type:name('OutputIntent'),S:name('GTS_PDFA1'),OutputConditionIdentifier:lib.PDFString.of('sRGB'),Info:lib.PDFString.of('sRGB'),DestOutputProfile:iccRef});
 out.catalog.set(name('OutputIntents'),out.context.obj([out.context.register(intent)]));
 const xmp='<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?>\n<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about="" xmlns:pdfaid="http://www.aiim.org/pdfa/ns/id/" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:xmp="http://ns.adobe.com/xap/1.0/" xmlns:pdf="http://ns.adobe.com/pdf/1.3/"><pdfaid:part>2</pdfaid:part><pdfaid:conformance>B</pdfaid:conformance><dc:format>application/pdf</dc:format><dc:title><rdf:Alt><rdf:li xml:lang="x-default">'+esc(title)+'</rdf:li></rdf:Alt></dc:title><xmp:CreatorTool>AlpineOffice</xmp:CreatorTool><xmp:CreateDate>'+date+'</xmp:CreateDate><xmp:ModifyDate>'+date+'</xmp:ModifyDate><pdf:Producer>AlpineOffice</pdf:Producer></rdf:Description></rdf:RDF></x:xmpmeta>\n<?xpacket end="w"?>';
 out.catalog.set(name('Metadata'),out.context.register(out.context.stream(new TextEncoder().encode(xmp),{Type:name('Metadata'),Subtype:name('XML')})));
 let font=null,allowed=null,withText=0,withoutText=0,clipped=0;
 for(let i=1;i<=pdf.numPages;i++){
  progress?.(i,pdf.numPages);
  const original=await pdf.getPage(i),v=original.getViewport({scale:1}),items=preserveText?(await original.getTextContent()).items.filter(t=>t.str?.trim()&&t.transform):[];
  if(items.length&&!font){const {default:fontkit}=await import('./pdf-tools/fontkit-0200.js');out.registerFontkit(fontkit);const res=await fetch(new URL('./pdf-tools/DejaVuSans.ttf',import.meta.url));if(!res.ok)throw Error('Lokale Archivschrift fehlt.');font=await out.embedFont(await res.arrayBuffer(),{subset:true});allowed=new Set(font.getCharacterSet())}
  const {canvas,width,height}=await renderPageImage(pdf,i,2.5);
  try{
   const img=await out.embedJpg(canvas.toDataURL('image/jpeg',.95)),p=out.addPage([width,height]);p.drawImage(img,{x:0,y:0,width,height});
   let count=0;if(items.length){
    const key=p.node.newFontDictionary(font.name,font.ref);
    for(const t of items){
     const x=t.transform[4],y=t.transform[5],a=t.transform[0],b=t.transform[1],c=t.transform[2],d=t.transform[3];
     const [px,py]=v.convertToViewportPoint(x,y),[ax,ay]=v.convertToViewportPoint(x+a,y+b),[cx,cy]=v.convertToViewportPoint(x+c,y+d);
     const len=Math.hypot(ax-px,ay-py),h=Math.hypot(cx-px,cy-py),w=Math.abs(t.width||len);if(!len||!h||!w)continue;
     // Keep text only if the approximate baseline bounds remain within the visible crop.
     const ux=(ax-px)/len,uy=(ay-py)/len,vx=(cx-px)/h,vy=(cy-py)/h;
     const pts=[[px,py],[px+ux*w,py+uy*w],[px+vx*h,py+vy*h],[px+ux*w+vx*h,py+uy*w+vy*h]];
     if(pts.some(([xx,yy])=>xx < -2||yy < -2||xx>width+2||yy>height+2)){clipped++;continue}
     const str=t.str.normalize('NFC');const absent=Array.from(str).find(ch=>!allowed.has(ch.codePointAt(0)));if(absent)throw Error('Seite '+i+': Die Archivschrift unterstützt „'+absent+'“ nicht. Wähle die reine Bildkopie, wenn du auf Textsuche verzichten kannst.');
     const natural=font.widthOfTextAtSize(str,1);if(!natural)continue;
     // The image retains the original appearance; invisible text is separately positioned.
     // Rendering mode 3 is invisible text, not an opacity overlay.
     p.pushOperators(lib.pushGraphicsState(),lib.beginText(),lib.setFontAndSize(key,1),lib.setTextRenderingMode(3),
      lib.setTextMatrix(ux*w/natural,-uy*w/natural,vx*h,-vy*h,px,height-py),lib.showText(font.encodeText(str)),lib.endText(),lib.popGraphicsState());count++;
    }
   }
   if(count)withText++;else withoutText++;
  }finally{canvas.width=1;canvas.height=1}
 }
 return {bytes:await out.save({useObjectStreams:false,addDefaultPage:false,updateFieldAppearances:false}),withText,withoutText,clipped};
}
