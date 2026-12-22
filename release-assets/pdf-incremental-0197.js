import {PDFDict,PDFArray,PDFName,PDFRef,PDFString,PDFHexString,PDFNumber,PDFSignature} from 'pdf-lib';
import {Buffer} from 'buffer';
const N=PDFName.of;
function rejected(){throw Error('INCREMENTAL_UNSUPPORTED')}
// Append only new/updated indirect objects. Never serialize the existing document again.
export async function appendSignature(doc,bytes,signer,name,reason,verify){
 const ctx=doc.context,source=Buffer.from(bytes),str=source.toString('latin1');
 const end=/startxref\s+(\d+)\s+%%EOF[\x00\t\r\n\f ]*$/.exec(str),prev=Number(end?.[1]);
 if(!end||!Number.isSafeInteger(prev)||!/^xref\s/.test(str.slice(prev,prev+12))||/\/XRefStm\b/.test(str)||ctx.trailerInfo.Encrypt||/\/DocMDP\b|\/FieldMDP\b/.test(str))rejected();
 const root=ctx.trailerInfo.Root,oldForm=doc.catalog.lookupMaybe(N('AcroForm'),PDFDict),page=doc.getPage(0),catalog=doc.catalog.clone(ctx);
 if(!(root instanceof PDFRef)||!oldForm||catalog.has(N('Perms'))||oldForm.has(N('XFA')))rejected();
 const fields=doc.getForm().getFields(),signed=fields.filter(f=>f instanceof PDFSignature),ranges=[];
 for(const field of signed){const dict=field.acroField.dict;if(dict.has(N('Lock')))rejected();const value=dict.lookupMaybe(N('V'),PDFDict);if(!value)rejected();if(value.has(N('Reference'))||value.has(N('Prop_Build'))&&value.has(N('Changes')))rejected();const range=value.lookupMaybe(N('ByteRange'),PDFArray);if(!range||range.size()!==4)rejected();const parts=Array.from({length:4},(_,i)=>range.lookup(i,PDFNumber).asNumber());ranges.push(parts.join(','));}
 const results=verify(bytes);if(!signed.length||signed.length>=50||results.length!==signed.length||new Set(ranges).size!==signed.length||results.some(r=>r.error||!r.contentOk||!r.signatureOk||!ranges.includes(r.range.join(',')))||!results.some(r=>r.coversCurrent))throw Error('PREVIOUS_SIGNATURE_INVALID');
 const priorFields=oldForm.lookupMaybe(N('Fields'),PDFArray);if(!priorFields)rejected();
 const form=oldForm.clone(ctx),formFields=priorFields.clone(ctx),pageDict=page.node.clone(ctx),annots=page.node.lookupMaybe(N('Annots'),PDFArray)?.clone(ctx)||ctx.obj([]);
 const sigRef=ctx.nextRef(),widgetRef=ctx.nextRef(),formRef=ctx.nextRef();
 let fieldName='AlpineSignature-'+sigRef.objectNumber;while(fields.some(f=>f.getName()===fieldName))fieldName+='x';
 const widget=ctx.obj({Type:'Annot',Subtype:'Widget',FT:'Sig',T:PDFString.of(fieldName),V:sigRef,P:page.ref,Rect:[0,0,0,0],F:132});
 formFields.push(widgetRef);annots.push(widgetRef);form.set(N('Fields'),formFields);form.set(N('SigFlags'),PDFNumber.of(3));catalog.set(N('AcroForm'),formRef);pageDict.set(N('Annots'),annots);
 const reserved=65536,slots='0000000000 0000000000 0000000000',now=new Date(),date='D:'+now.toISOString().replace(/[-:T]/g,'').slice(0,14)+'Z';
 const signature=`<< /Type /Sig /Filter /Adobe.PPKLite /SubFilter /adbe.pkcs7.detached /ByteRange [0 ${slots}] /Contents <${'0'.repeat(reserved)}> /Name ${PDFHexString.fromText(name)} /Reason ${PDFHexString.fromText(reason)} /M ${PDFString.of(date)} >>`;
 const objects=[[root,catalog],[page.ref,pageDict],[formRef,form],[widgetRef,widget],[sigRef,signature]].sort((a,b)=>a[0].objectNumber-b[0].objectNumber);
 const chunks=[source,Buffer.from('\n')],entries=[];let offset=source.length+1,signatureStart=-1;
 for(const [ref,obj] of objects){const block=Buffer.from(`${ref.objectNumber} ${ref.generationNumber} obj\n${obj}\nendobj\n`,'latin1');entries.push([ref,offset]);if(ref===sigRef)signatureStart=offset;chunks.push(block);offset+=block.length;}
 const xref=offset;let tail='xref\n';for(const [ref,at] of entries){if(at>=1e10||ref.generationNumber>65535)rejected();tail+=`${ref.objectNumber} 1\n${String(at).padStart(10,'0')} ${String(ref.generationNumber).padStart(5,'0')} n \n`;}
 const trailer=ctx.obj({Size:ctx.largestObjectNumber+1,Root:root,Prev:prev});for(const key of ['Info','ID'])if(ctx.trailerInfo[key])trailer.set(N(key),ctx.trailerInfo[key]);
 tail+=`trailer\n${trailer}\nstartxref\n${xref}\n%%EOF\n`;chunks.push(Buffer.from(tail,'latin1'));const prepared=Buffer.concat(chunks);
 const local=prepared.subarray(signatureStart).toString('latin1'),a=signatureStart+local.indexOf('/Contents <')+'/Contents '.length,b=a+reserved+2,br=signatureStart+local.indexOf(slots);
 if(prepared[a]!==60||prepared[b-1]!==62||br<signatureStart||String(prepared.length).length>10)rejected();
 const values=[a,b,prepared.length-b].map(v=>String(v).padStart(10,'0')).join(' ');prepared.write(values,br,'ascii');
 const cms=await signer.sign(Buffer.concat([prepared.subarray(0,a),prepared.subarray(b)]),now),hex=Buffer.from(cms).toString('hex');if(hex.length>reserved)throw Error('SIGNATURE_TOO_LARGE');prepared.write(hex.padEnd(reserved,'0'),a+1,'ascii');
 if(!prepared.subarray(0,source.length).equals(source))throw Error('PREVIOUS_SIGNATURE_INVALID');
 const check=verify(prepared);if(check.length!==results.length+1||check.some(r=>r.error||!r.contentOk||!r.signatureOk)||!check.at(-1).coversCurrent)throw Error('SIGN_FAILED');return prepared;
}
