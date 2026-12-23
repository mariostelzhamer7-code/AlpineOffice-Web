/* Copy PDF pages and their optional-content catalog using one object map.
   Layer names are not used as identity: matching names across files remain independent. */
const N=(l,k)=>l.PDFName.of(k);
const items=a=>a?Array.from({length:a.size()},(_,i)=>a.get(i)):[];
const arr=(d,l,k)=>d?.lookupMaybe(N(l,k),l.PDFArray);
const dict=(d,l,k)=>d?.lookupMaybe(N(l,k),l.PDFDict);
const fail=s=>{throw Error(s)};
const contains=(a,r)=>a.some(x=>String(x)===String(r));
function inspect(doc,l){
 const p=dict(doc.catalog,l,'OCProperties');if(!p)return null;
 const groups=items(arr(p,l,'OCGs')),d=dict(p,l,'D'),configs=items(arr(p,l,'Configs')).map(r=>doc.context.lookup(r));
 if(!d||groups.some(r=>!(r instanceof l.PDFRef)||String(doc.context.lookup(r)?.get?.(N(l,'Type')))!=='/OCG')||configs.some(c=>!(c instanceof l.PDFDict)))fail('Ungültige oder nicht unterstützte PDF-Ebenenkonfiguration.');
 return {p,groups,d,configs}
}
function state(c,l,groups,{defaultConfig=false}={}){
 const base=String(c.get(N(l,'BaseState'))||'/ON'),on=items(arr(c,l,'ON')),off=items(arr(c,l,'OFF'));
 if(!['/ON','/OFF','/Unchanged'].includes(base)||on.some(r=>contains(off,r)))fail('Widersprüchliche Ebenensichtbarkeit.');
 if(defaultConfig&&base==='/Unchanged')fail('Eine Standardkonfiguration mit unverändertem Sichtbarkeitsmodus kann noch nicht sicher zusammengeführt werden.');
 const yes=[],no=[];
 for(const r of groups){if(contains(on,r)||(base==='/ON'&&!contains(off,r)))yes.push(r);else if(contains(off,r)||base==='/OFF')no.push(r)}
 return {yes,no}
}
function setArray(d,c,l,key,values){if(values.length)c.set(N(l,key),d.context.obj(values));else c.delete(N(l,key))}
function order(c,l,groups){return c.has(N(l,'Order'))?items(arr(c,l,'Order')):groups}
function intent(c,l){const v=c.lookup(N(l,'Intent'));return v instanceof l.PDFArray?items(v):v?[v]:[N(l,'View')]}
function union(a,b){return [...a,...b.filter(v=>!contains(a,v))]}
function combineConfigs(doc,l,first,firstGroups,second,secondGroups,{alternate=false}={}){
 const out=first.clone(doc.context),a=state(first,l,firstGroups,{defaultConfig:!alternate}),b=alternate?{yes:[],no:[]}:state(second,l,secondGroups,{defaultConfig:true});
 out.set(N(l,'BaseState'),N(l,alternate?'Unchanged':'ON'));
 setArray(doc,out,l,'ON',[...a.yes,...b.yes]);setArray(doc,out,l,'OFF',[...a.no,...b.no]);
 setArray(doc,out,l,'Order',[...order(first,l,firstGroups),...order(second,l,secondGroups)]);
 for(const k of ['Locked','RBGroups','AS'])setArray(doc,out,l,k,[...items(arr(first,l,k)),...items(arr(second,l,k))]);
 setArray(doc,out,l,'Intent',union(intent(first,l),intent(second,l)));
 // One configuration cannot represent two conflicting list-mode settings.
 if(String(first.get(N(l,'ListMode'))||'/AllPages')!==String(second.get(N(l,'ListMode'))||'/AllPages'))out.set(N(l,'ListMode'),N(l,'AllPages'));
 return out
}
function mergeCatalog(doc,l,incoming){
 const previous=inspect(doc,l);
 if(!previous){doc.catalog.set(N(l,'OCProperties'),incoming);return}
 const srcGroups=items(arr(incoming,l,'OCGs')),srcDefault=dict(incoming,l,'D'),srcConfigs=items(arr(incoming,l,'Configs')).map(r=>doc.context.lookup(r));
 const combined=combineConfigs(doc,l,previous.d,previous.groups,srcDefault,srcGroups),alternates=[
  ...previous.configs.map(c=>combineConfigs(doc,l,c,previous.groups,srcDefault,srcGroups,{alternate:true})),
  ...srcConfigs.map(c=>combineConfigs(doc,l,c,srcGroups,previous.d,previous.groups,{alternate:true}))
 ];
 const result=previous.p.clone(doc.context);
 setArray(doc,result,l,'OCGs',[...previous.groups,...srcGroups]);result.set(N(l,'D'),combined);setArray(doc,result,l,'Configs',alternates);
 doc.catalog.set(N(l,'OCProperties'),result)
}
function formPresent(doc,l){const f=dict(doc.catalog,l,'AcroForm');return !!arr(f,l,'Fields')?.size()||!!f?.has(N(l,'XFA'))}
export async function copyOrganizedPages(dest,source,indices,l){
 if(!indices.length||new Set(indices).size!==indices.length||indices.some(i=>!Number.isInteger(i)||i<0||i>=source.getPageCount()))fail('Ungültige oder doppelte Seitenauswahl.');
 const src=inspect(source,l);if(!src){for(const p of await dest.copyPages(source,indices))dest.addPage(p);return}
 const selected=indices.map(i=>source.getPage(i)),selectedRefs=new Set(selected.map(p=>String(p.ref))),selectedNodes=new Set(selected.map(p=>p.node)),copyForm=formPresent(source,l);
 if(copyForm&&(dict(source.catalog,l,'AcroForm')?.has(N(l,'XFA'))||source.getForm().getFields().some(f=>f instanceof l.PDFSignature)))fail('XFA- oder signierte Formulare werden nicht in neue Ebenen-PDFs kopiert.');
 if(copyForm&&(indices.length!==source.getPageCount()||formPresent(dest,l)))fail('PDF mit Ebenen und Formularen: Nur alle Seiten in ein Dokument ohne Formularfelder übernehmen. Teilkopien oder zusammengeführte Formularstrukturen werden noch nicht unterstützt.');
 await source.flush();
 const copier=l.PDFObjectCopier.for(source.context,dest.context),original=copier.copy.bind(copier);
 // Do not accidentally follow annotations or destinations into a page which was not selected.
 copier.copy=o=>{
  const target=o instanceof l.PDFRef?source.context.lookup(o):o;
  if(target instanceof l.PDFPageLeaf&&!(o instanceof l.PDFRef?selectedRefs.has(String(o)):selectedNodes.has(target)))fail('Die Seitenauswahl enthält einen Verweis auf eine nicht ausgewählte Seite. Bitte verknüpfte Seiten gemeinsam exportieren.');
  if(target instanceof l.PDFPageTree)fail('Nicht unterstützter Verweis auf den ursprünglichen Seitenbaum.');
  return original(o)
 };
 // Copy by reference (not just node) so links/widgets to copied pages resolve to the right page.
 const pages=selected.map(p=>{const ref=copier.copy(p.ref),node=dest.context.lookup(ref);if(!(node instanceof l.PDFPageLeaf))fail('PDF-Seite konnte nicht kopiert werden.');return l.PDFPage.of(node,ref,dest)});
 const incoming=copier.copy(src.p);
 mergeCatalog(dest,l,incoming);
 if(copyForm){const f=source.catalog.get(N(l,'AcroForm'));dest.catalog.set(N(l,'AcroForm'),copier.copy(f));dest.formCache?.invalidate();const rules=source.catalog.get(N(l,'AlpineFormRules'));if(rules)dest.catalog.set(N(l,'AlpineFormRules'),copier.copy(rules))}
 for(const p of pages)dest.addPage(p)
}
