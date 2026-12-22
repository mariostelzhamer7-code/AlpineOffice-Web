import {configure,encrypt,decrypt,optimize,inspect,check} from './pdf-tools/qpdf/index.js';
configure({wasmUrl:new URL('./pdf-tools/qpdf/qpdf.wasm',import.meta.url)});
self.onmessage=async({data:{op,bytes,options}})=>{
 try{
  let result;
  if(op==='encrypt'){result=await encrypt(bytes,options);const metadata=await inspect(result.bytes);if(!metadata.encrypted||!metadata.needsPassword)throw Error('Passwortschutz konnte nicht verifiziert werden.')}
  else if(op==='decrypt'){result=await decrypt(bytes,options.password);const metadata=await inspect(result.bytes);if(metadata.encrypted)throw Error('Entschlüsselung nicht bestätigt.')}
  else if(op==='optimize')result=await optimize(bytes,{objectStreams:'generate',compressStreams:true,recompressFlate:true,removeUnreferenced:true,linearize:false});
  else if(op==='check')result=await check(bytes);
  else if(op==='inspect')result=await inspect(bytes,options?.password);
  else throw Error('Unbekannte PDF-Funktion.');
  const payload=result.bytes?{bytes:result.bytes,warnings:result.warnings||[]}:{...result};
  self.postMessage({ok:true,result:payload},result.bytes?[result.bytes.buffer]:[])
 }catch(err){
  // Never expose CLI diagnostics containing user-supplied password arguments.
  self.postMessage({ok:false,code:err?.code||'PDF_ERROR'})
 }
}
