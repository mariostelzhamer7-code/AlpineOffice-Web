import forge from 'node-forge';
import {Buffer} from 'buffer';
// Supported detached CMS signatures: RSA PKCS#1 and SHA-256/384/512.
// Integrity of signed revision is not a trusted identity or certificate-chain validation.
const digestTypes={'2.16.840.1.101.3.4.2.1':'sha256','2.16.840.1.101.3.4.2.2':'sha384','2.16.840.1.101.3.4.2.3':'sha512'};
const oid=o=>forge.asn1.derToOid(o.value);
const der=o=>forge.asn1.toDer(o).getBytes();
function verifyOne(bytes,range,anchors){
 const [zero,a,b,n]=range;if(zero!==0||a<1||b<=a||n<1||b+n>bytes.length)throw Error('Ungültiger ByteRange');
 const gap=Buffer.from(bytes.subarray(a,b)).toString('ascii');if(!/^<\s*[0-9a-f\s]+>$/i.test(gap))throw Error('Signaturdaten liegen nicht im ByteRange-Ausschnitt');
 const raw=Buffer.from(gap.slice(1,-1).replace(/\s/g,''),'hex');let len=raw[1],start=2;if(len&128){const k=len&127;if(k>4||k<1)throw Error('Ungültiger CMS-Längenwert');len=0;for(let i=0;i<k;i++)len=len*256+raw[2+i];start+=k}if(start+len>raw.length)throw Error('Unvollständige CMS-Daten');const cms=forge.asn1.fromDer(forge.util.createBuffer(raw.subarray(0,start+len).toString('binary')));
 if(oid(cms.value[0])!=='1.2.840.113549.1.7.2')throw Error('Kein CMS SignedData');
 const sd=cms.value[1].value[0].value,certs=sd.find(v=>v.tagClass===128&&v.type===0)?.value||[],signerSet=sd.at(-1),signers=signerSet.value;if(signers.length!==1)throw Error('Mehrere CMS-Signer in einem Block werden noch nicht unterstützt.');
 const si=signers[0].value,sid=si[1],algo=digestTypes[oid(si[2].value[0])],attrs=si[3];if(!algo||!attrs||attrs.tagClass!==128||attrs.type!==0||sid.type!==16)throw Error('Nicht unterstützte Signaturkodierung');
 const sigAlgo=oid(si[4].value[0]);if(!['1.2.840.113549.1.1.1','1.2.840.113549.1.1.11','1.2.840.113549.1.1.12','1.2.840.113549.1.1.13'].includes(sigAlgo))throw Error('Nur RSA-PKCS#1-Signaturen werden unterstützt.');
 const digestAttr=attrs.value.find(v=>oid(v.value[0])==='1.2.840.113549.1.9.4');if(!digestAttr)throw Error('CMS-Nachrichtendigest fehlt');
 const md=forge.md[algo].create();md.update(Buffer.from(bytes.subarray(0,a)).toString('binary'));md.update(Buffer.from(bytes.subarray(b,b+n)).toString('binary'));const contentOk=md.digest().getBytes()===digestAttr.value[1].value[0].value;
 const signerSerial=forge.util.bytesToHex(sid.value[1].value).replace(/^0+/,'').toLowerCase(),issuer=der(sid.value[0]);let cert;
 for(const node of certs){try{const c=forge.pki.certificateFromAsn1(node),tbs=node.value[0].value,issuerNode=tbs[tbs[0].tagClass===128?3:2];if(c.serialNumber.replace(/^0+/,'').toLowerCase()===signerSerial&&der(issuerNode)===issuer){cert=c;break}}catch{}}
 if(!cert||!cert.publicKey?.verify)throw Error('Passendes RSA-Zertifikat fehlt');
 const signedAttrs=forge.asn1.create(forge.asn1.Class.UNIVERSAL,forge.asn1.Type.SET,true,attrs.value),hash=forge.md[algo].create();hash.update(der(signedAttrs));let signatureOk=false;try{signatureOk=cert.publicKey.verify(hash.digest().getBytes(),si[5].value)}catch{}
 const date=new Date();let trust='unknown';
 if(anchors.length){const fingerprint=c=>forge.md.sha256.create().update(der(forge.pki.certificateToAsn1(c))).digest().toHex();
  const exact=anchors.some(c=>fingerprint(c)===fingerprint(cert));
  if(exact&&date>=cert.validity.notBefore&&date<=cert.validity.notAfter&&contentOk&&signatureOk)trust='explicit';
  else if(contentOk&&signatureOk){try{const candidates=certs.map(n=>{try{return forge.pki.certificateFromAsn1(n)}catch{return null}}).filter(Boolean),chain=[cert],seen=new Set([fingerprint(cert)]),store=forge.pki.createCaStore(anchors);for(let i=0;i<8;i++){const last=chain.at(-1);if(anchors.some(c=>fingerprint(c)===fingerprint(last)))break;const choices=[...candidates,...anchors].filter(c=>!seen.has(fingerprint(c))&&last.isIssuer(c));const parent=choices.find(c=>{try{return c.verify(last)}catch{return false}});if(!parent)break;chain.push(parent);seen.add(fingerprint(parent));}if(chain.length>1&&anchors.some(c=>fingerprint(c)===fingerprint(chain.at(-1)))&&forge.pki.verifyCertificateChain(store,chain,{validityCheckDate:date}))trust='chain';}catch{}}
 }
 return {range,trust,name:cert.subject.getField('CN')?.value||'Unbekannt',contentOk,signatureOk,coversCurrent:b+n===bytes.length,timeValid:date>=cert.validity.notBefore&&date<=cert.validity.notAfter,notBefore:cert.validity.notBefore.toISOString(),notAfter:cert.validity.notAfter.toISOString(),algorithm:algo.toUpperCase()}
}
export function verifyBytes(bytes,pem=''){
 const anchors=[];if(pem){const blocks=String(pem).match(/-----BEGIN CERTIFICATE-----[\s\S]*?-----END CERTIFICATE-----/g)||[];if(!blocks.length||blocks.length>32)throw Error('INVALID_CERTIFICATES');for(const block of blocks)anchors.push(forge.pki.certificateFromPem(block));}
 const source=Buffer.from(bytes).toString('latin1'),re=/\/ByteRange\s*\[\s*(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*\]/g,results=[];for(const m of source.matchAll(re)){if(results.length>=50){results.push({error:'Mehr als 50 Signaturen; Prüfung nicht vollständig.'});break}try{results.push(verifyOne(bytes,m.slice(1).map(Number),anchors))}catch(err){results.push({error:err.message})}}return results;
}
