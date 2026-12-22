function alpUpdatesPage(){
 const notes=["Neuer Menüpunkt Updates mit manueller Versionsprüfung.","AlpinePDF: Lesezeichen, visueller Vergleich und Stapelverarbeitung.","Erweiterte PDF-Formularfelder und numerischer Excel-Export.","PDF-Dateien bis 60 MiB und zusätzliche lokale Wiederherstellungspunkte."];
 const status=e("p",{role:"status","aria-live":"polite",class:"alp-update-status"},"Noch nicht geprüft.");
 const latest=e("p",{},"Verfügbare Version: noch nicht geprüft");
 const remoteNotes=e("ul",{});
 const install=t("Update installieren",()=>{}, {class:"primary",disabled:true});
 const check=t("Nach Updates suchen",$(async()=>{check.disabled=true;install.disabled=true;status.textContent="Suche nach Updates …";try{
  const response=await fetch("./version.json?check="+Date.now(),{cache:"no-store",signal:AbortSignal.timeout(15000)});
  if(!response.ok)throw Error("Server nicht erreichbar");
  const release=await response.json();if(!/^\d+\.\d+\.\d+$/.test(release.version))throw Error("Ungültige Versionsinformation");
  latest.textContent="Verfügbare Version: "+release.version;
  const a=release.version.split(".").map(Number),b=yn.split(".").map(Number);
  const diff=a.findIndex((v,i)=>v!==b[i]);const newer=diff>=0&&a[diff]>b[diff];
  remoteNotes.replaceChildren(...(newer&&Array.isArray(release.notes)?release.notes.slice(0,20).map(n=>e("li",{},String(n).slice(0,500))):[]));
  status.textContent=newer?"Eine neue Version ist verfügbar.":"Du verwendest die aktuelle Version.";
  install.disabled=!newer;
 }catch{latest.textContent="Verfügbare Version: unbekannt";remoteNotes.replaceChildren();status.textContent="Updateprüfung nicht möglich. Prüfe deine Internetverbindung. Offline bleibt AlpineOffice nutzbar."}finally{check.disabled=false}}),{class:"primary"});
 install.addEventListener("click",$(async()=>{if(Tn.length||En.size){status.textContent="Bitte zuerst alle offenen Dokumente speichern und schließen. Danach kannst du das Update installieren.";return}if(!await Rn("AlpineOffice aktualisieren und neu laden? Lokal gespeicherte Dokumente bleiben erhalten."))return;
 install.disabled=true;check.disabled=true;status.textContent="Update wird vorbereitet …";
 try{const registration=await navigator.serviceWorker?.getRegistration();if(registration){await registration.update();const worker=registration.installing||registration.waiting;if(worker){await new Promise((resolve,reject)=>{const end=()=>{if(worker.state==="activated"){clearTimeout(timer);resolve()}else if(worker.state==="redundant"){clearTimeout(timer);reject(Error("Installation fehlgeschlagen"))}};const timer=setTimeout(()=>reject(Error("Zeitüberschreitung")),90000);worker.addEventListener("statechange",end);end()})}}if(Tn.length||En.size)throw Error("Bitte offene Dokumente schließen.");location.reload()}catch(err){status.textContent="Update noch nicht installiert. "+err.message;install.disabled=false;check.disabled=false}}));
 return e("div",{class:"subpage alpine-updates"},e("h1",{},"Updates"),e("section",{class:"panel settings"},e("h2",{},"AlpineOffice aktualisieren"),e("p",{},"Installierte Version: ",e("strong",{},yn+" (Vorschau)")),latest,e("div",{class:"alp-update-actions"},check,install),status,remoteNotes,e("p",{},"Die Updateprüfung benötigt Internet. Dokumente werden dabei nicht übertragen.")),e("section",{class:"panel settings"},e("h2",{},"Neuerungen in "+yn),e("ul",{},...notes.map(n=>e("li",{},n)))));
}
