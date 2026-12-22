import {PDFDocument,PDFSignature} from 'pdf-lib';
import {pdflibAddPlaceholder} from '@signpdf/placeholder-pdf-lib';
import {P12Signer} from '@signpdf/signer-p12';
import signpdf from '@signpdf/signpdf';
import {Buffer} from 'buffer';
import forge from 'node-forge';
import {appendSignature} from './pdf-incremental-0197.js';
import {verifyBytes} from './pdf-verify-0197-core.js';
self.onmessage=async({data:{bytes,certificate,password,reason}})=>{
 try{
  const doc=await PDFDocument.load(bytes,{updateMetadata:false});
  const existing=doc.getForm().getFields().some(f=>f instanceof PDFSignature);
  if(!existing&&verifyBytes(bytes).length)throw Error('INCREMENTAL_UNSUPPORTED');
  const p12=forge.pkcs12.pkcs12FromAsn1(forge.asn1.fromDer(forge.util.createBuffer(Buffer.from(certificate).toString('binary'))),false,password);
  const c=p12.getBags({bagType:forge.pki.oids.certBag})[forge.pki.oids.certBag]||[];
  const keys=p12.getBags({bagType:forge.pki.oids.pkcs8ShroudedKeyBag})[forge.pki.oids.pkcs8ShroudedKeyBag]||[];
  const plainKeys=p12.getBags({bagType:forge.pki.oids.keyBag})[forge.pki.oids.keyBag]||[];
  const key=[...keys,...plainKeys][0]?.key;if(!key?.n||!key?.e)throw Error('UNSUPPORTED_KEY');
  const cert=c.map(x=>x.cert).find(x=>x?.publicKey?.n?.compareTo(key.n)===0&&x?.publicKey?.e?.compareTo(key.e)===0);
  if(!cert)throw Error('CERTIFICATE_MISSING');
  const now=new Date();if(now<cert.validity.notBefore||now>cert.validity.notAfter)throw Error('CERTIFICATE_EXPIRED');
  const name=String(cert.subject.getField('CN')?.value||'Zertifikat').replace(/[^\x20-\x7e]/g,'?').slice(0,200);
  const signer=new P12Signer(Buffer.from(certificate),{passphrase:password});
  if(existing){const signed=await appendSignature(doc,bytes,signer,name,String(reason||'Unterschrift').replace(/[^\x20-\x7e]/g,'?').slice(0,200),verifyBytes);const result=new Uint8Array(signed);self.postMessage({ok:true,result:{bytes:result,name}},[result.buffer]);return;}
  // Reserve sufficient room for chain and detached CMS.
  pdflibAddPlaceholder({pdfDoc:doc,reason:String(reason||'Unterschrift').replace(/[^\x20-\x7e]/g,'?').slice(0,200),contactInfo:'',name,location:'',signatureLength:32768});
  const prepared=await doc.save({useObjectStreams:false,addDefaultPage:false,updateFieldAppearances:false});
  const signed=await (signpdf.default||signpdf).sign(Buffer.from(prepared),signer);
  const result=new Uint8Array(signed);self.postMessage({ok:true,result:{bytes:result,name}},[result.buffer])
 }catch(err){const code=['INCREMENTAL_UNSUPPORTED','PREVIOUS_SIGNATURE_INVALID','SIGNATURE_TOO_LARGE','UNSUPPORTED_KEY','CERTIFICATE_MISSING','CERTIFICATE_EXPIRED'].includes(err.message)?err.message:'SIGN_FAILED';self.postMessage({ok:false,code})}
}
