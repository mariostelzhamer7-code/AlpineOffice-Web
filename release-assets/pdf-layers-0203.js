/* Native PDF optional content groups (ISO 32000). Never flatten imported layers. */
const name=(l,s)=>l.PDFName.of(s);
const entries=a=>a?Array.from({length:a.size()},(_,i)=>a.get(i)):[];
const same=(a,b)=>String(a)===String(b);
function dict(o,l,k){return o?.lookupMaybe(name(l,k),l.PDFDict)}
function arr(o,l,k){return o?.lookupMaybe(name(l,k),l.PDFArray)}
function ensure(doc,o,l,k,type){let v=type==='array'?arr(o,l,k):dict(o,l,k);if(!v){v=doc.context.obj(type==='array'?[]:{});o.set(name(l,k),v)}return v}
function config(doc,l,create=false){
 let props=dict(doc.catalog,l,'OCProperties');if(!props&&!create)return null;
 props??=ensure(doc,doc.catalog,l,'OCProperties','dict');
 let groups=arr(props,l,'OCGs'),d=dict(props,l,'D');
 if(create){groups??=ensure(doc,props,l,'OCGs','array');d??=ensure(doc,props,l,'D','dict');if(!d.has(name(l,'BaseState')))d.set(name(l,'BaseState'),name(l,'ON'))}
 return {props,groups,d}
}
function setMember(doc,d,l,key,ref,on){
 const a=ensure(doc,d,l,key,'array');for(let i=a.size()-1;i>=0;i--)if(same(a.get(i),ref))a.remove(i);if(on)a.push(ref)
}
function member(d,l,key,ref){return entries(arr(d,l,key)).some(r=>same(r,ref))}
function readName(g,l){const v=g.get(name(l,'Name'));try{return v?.decodeText()||'Unbenannte Ebene'}catch{return 'Unbenannte Ebene'}}
export function layers(doc,l){
 const c=config(doc,l);if(!c)return [];
 return entries(c.groups).filter(r=>r instanceof l.PDFRef).map(ref=>{
 const g=doc.context.lookup(ref);if(!(g instanceof l.PDFDict)||String(g.get(name(l,'Type')))!=='/OCG')return null;
 const radio=entries(arr(c.d,l,'RBGroups')).some(a=>{const v=doc.context.lookup(a);return v instanceof l.PDFArray&&entries(v).some(r=>same(r,ref))});
 return {id:String(ref),ref,name:readName(g,l),visible:member(c.d,l,'ON',ref)||(!member(c.d,l,'OFF',ref)&&String(c.d?.get(name(l,'BaseState')))!=='/OFF'),locked:member(c.d,l,'Locked',ref),radio};
 }).filter(Boolean)
}
function find(doc,l,id){const g=layers(doc,l).find(o=>o.id===id);if(!g)throw Error('Ebene nicht mehr vorhanden.');return g}
function clean(s){s=String(s).trim();if(!s||s.length>150)throw Error('Bitte einen Ebenennamen mit 1–150 Zeichen eingeben.');return s}
export function createLayer(doc,l,label){
 label=clean(label);const c=config(doc,l,true),ref=doc.context.register(doc.context.obj({Type:'OCG',Name:l.PDFHexString.fromText(label)}));
 // If an imported PDF has no explicit order, preserve the implicit list.
 let order=arr(c.d,l,'Order');if(!order){order=ensure(doc,c.d,l,'Order','array');for(const r of entries(c.groups))order.push(r)}
 c.groups.push(ref);order.push(ref);setMember(doc,c.d,l,'ON',ref,true);return String(ref)
}
export function renameLayer(doc,l,id,label){const g=find(doc,l,id);if(g.locked)throw Error('Ebene ist gesperrt.');doc.context.lookup(g.ref).set(name(l,'Name'),l.PDFHexString.fromText(clean(label)))}
export function lockLayer(doc,l,id,locked){const g=find(doc,l,id),c=config(doc,l,true);setMember(doc,c.d,l,'Locked',g.ref,locked)}
export function showLayer(doc,l,id,visible){
 const g=find(doc,l,id);if(g.locked)throw Error('Ebene ist gesperrt.');if(g.radio)throw Error('Diese Ebene gehört zu einer verknüpften Auswahlgruppe. Die ursprüngliche Konfiguration bleibt erhalten.');
 const c=config(doc,l,true);setMember(doc,c.d,l,'ON',g.ref,visible);setMember(doc,c.d,l,'OFF',g.ref,!visible)
}
export function layerForProperty(doc,p,l,key){
 if(!key?.startsWith('/'))return null;
 const ref=dict(p.node.Resources(),l,'Properties')?.get(name(l,key.slice(1)));return ref instanceof l.PDFRef?layers(doc,l).find(g=>same(g.ref,ref))||null:null
}
export function assignLayer(doc,p,l,obj,id){
 const g=find(doc,l,id);if(g.locked)throw Error('Zielebene ist gesperrt.');
 if(obj.layerKey){const old=layerForProperty(doc,p,l,obj.layerKey);if(!old||old.locked)throw Error('Quell-Ebene ist gesperrt oder nicht eindeutig.');if(old.id===id)return}
 const raw=p.node.get(name(l,'Contents')),v=doc.context.lookup(raw),refs=v instanceof l.PDFArray?entries(v):[raw],ref=refs[obj.stream];
 if(!ref||String(ref)!==obj.ref)throw Error('Das PDF-Objekt wurde inzwischen verändert.');
 const stream=doc.context.lookup(ref),data=l.decodePDFRawStream(stream).decode();let s='';for(let i=0;i<data.length;i+=8192)s+=String.fromCharCode(...data.subarray(i,i+8192));
 const a=obj.wrapperStart??obj.start,b=obj.wrapperEnd??obj.end,expected=obj.wrapperOriginal??obj.original;if(s.slice(a,b)!==expected)throw Error('Das PDF-Objekt wurde inzwischen verändert.');
 const resources=p.node.Resources().clone(doc.context),existing=dict(resources,l,'Properties'),properties=existing?existing.clone(doc.context):doc.context.obj({});
 let key='AlpineLayer',i=0;while(properties.has(name(l,key)))key='AlpineLayer'+(++i);properties.set(name(l,key),g.ref);resources.set(name(l,'Properties'),properties);p.node.set(name(l,'Resources'),resources);
 const next=s.slice(0,a)+'\n/OC /'+key+' BDC\n'+obj.original+'\nEMC\n'+s.slice(b);
 refs[obj.stream]=doc.context.register(doc.context.flateStream(Uint8Array.from(next,c=>c.charCodeAt(0))));p.node.set(name(l,'Contents'),doc.context.obj(refs));
}
