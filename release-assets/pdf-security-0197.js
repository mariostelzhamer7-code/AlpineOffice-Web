function workerCall(path,job,transfer=[]){
 return new Promise((resolve,reject)=>{
  const w=new Worker(new URL(path,import.meta.url),{type:'module'});
  let done=false;const finish=(error,result)=>{if(done)return;done=true;clearTimeout(timer);w.terminate();if(error)reject(error);else resolve(result)};
  const timer=setTimeout(()=>finish(Error('PDF-Verarbeitung hat zu lange gedauert.')),120000);
  w.onmessage=({data})=>{if(data.ok)finish(null,data.result);else{const errors={WRONG_PASSWORD:'Das Passwort ist falsch.',INVALID_ARGUMENT:'Ungültige Einstellungen.',INCREMENTAL_UNSUPPORTED:'Diese PDF-Struktur oder Signaturberechtigung erlaubt hier keine weitere Signatur.',PREVIOUS_SIGNATURE_INVALID:'Vorhandene Signaturen konnten nicht vollständig bestätigt werden. Keine Änderung vorgenommen.',SIGNATURE_TOO_LARGE:'Der Signaturblock ist zu groß.',INVALID_CERTIFICATES:'Bitte gültige PEM-Zertifikate (max. 32) auswählen.',UNSUPPORTED_KEY:'Nur RSA-Zertifikate in PKCS#12 werden unterstützt.',CERTIFICATE_MISSING:'Kein passendes Zertifikat zum privaten Schlüssel gefunden.',CERTIFICATE_EXPIRED:'Das Zertifikat liegt außerhalb seines Gültigkeitszeitraums.',SIGN_FAILED:'Signatur konnte nicht erstellt werden. Prüfe Zertifikatsdatei und Passwort.'};const e=Error(errors[data.code]||'PDF-Verarbeitung fehlgeschlagen.');e.code=data.code;finish(e)}};
  w.onerror=()=>finish(Error('Lokales PDF-Modul konnte nicht ausgeführt werden.'));
  try{w.postMessage(job,transfer)}catch(e){finish(e)}
 })
}
export function qpdf(op,bytes,options={}){const data=bytes.slice();return workerCall('./pdf-qpdf-0191-worker.js',{op,bytes:data,options},[data.buffer])}
export function signPdf(bytes,certificate,password,reason){const data=bytes.slice(),cert=certificate.slice();return workerCall('./pdf-tools/pdf-sign-0197-worker.js',{bytes:data,certificate:cert,password,reason},[data.buffer,cert.buffer])}
export function verifyPdf(bytes,pem=''){const data=bytes.slice();return workerCall('./pdf-tools/pdf-verify-0197-worker.js',{bytes:data,pem},[data.buffer])}
