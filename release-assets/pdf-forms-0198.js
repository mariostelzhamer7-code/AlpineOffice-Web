/* Local AcroForm workflow: declarative, bounded rules, never execute embedded scripts. */
const KEY='AlpineFormRules', formats=['text','number','currency','date','email'], operations=['sum','sub','mul','div','min','max','percent'], MAXRULES=200;
const fail=msg=>{throw Error(msg)};
const empty=v=>v===false||v==null||(Array.isArray(v)?!v.length:String(v).trim()==='');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
export function formFields(doc,lib){
 const fields=new Map();
 for(const f of doc.getForm().getFields()){
  let type,value,options=[],multiple=false;
  if(f instanceof lib.PDFTextField){type=f.isMultiline()?'multiline':'text';value=f.getText()||'';}
  else if(f instanceof lib.PDFCheckBox){type='checkbox';value=f.isChecked();}
  else if(f instanceof lib.PDFRadioGroup){type='radio';value=f.getSelected()||'';options=f.getOptions();}
  else if(f instanceof lib.PDFDropdown||f instanceof lib.PDFOptionList){type='select';options=f.getOptions();multiple=!!f.isMultiselect?.();const selected=f.getSelected();value=multiple?selected:selected[0]||'';}
  else continue;
  const name=f.getName();fields.set(name,{name,type,value,options,multiple,required:f.isRequired(),readOnly:f.isReadOnly(),maxLength:f.getMaxLength?.(),field:f});
 }
 return fields;
}
export function readFormRules(doc,lib){
 const obj=doc.catalog.lookupMaybe(lib.PDFName.of(KEY),lib.PDFHexString);if(!obj)return [];
 const s=obj.decodeText();if(s.length>250000)fail('Formularregeln sind zu groß.');let rules;try{rules=JSON.parse(s)}catch{fail('Formularregeln sind beschädigt.')}
 if(!Array.isArray(rules)||rules.length>MAXRULES)fail('Ungültige Formularregeln.');return rules;
}
export function saveFormRules(doc,lib,rules){if(rules.length)doc.catalog.set(lib.PDFName.of(KEY),lib.PDFHexString.fromText(JSON.stringify(rules)));else doc.catalog.delete(lib.PDFName.of(KEY));}
export const fieldValues=fields=>new Map([...fields].map(([n,f])=>[n,f.value]));
function number(v){if(typeof v!=='string'||!/^[-+]?\d+(?:[.,]\d+)?$/.test(v.trim()))return NaN;const n=Number(v.trim().replace(',','.'));return Number.isFinite(n)&&Math.abs(n)<=1e12?n:NaN}
function decimal(n,d){if(!Number.isFinite(n)||Math.abs(n)>1e12)fail('Ergebnis außerhalb des unterstützten Zahlenbereichs.');return (d==null?String(Number(n.toFixed(8))):n.toFixed(d)).replace('.',',');}
function date(v){const s=String(v).trim();let m=/^(\d{2})\.(\d{2})\.(\d{4})$/.exec(s),y,mo,d;if(m){[,d,mo,y]=m}else{m=/^(\d{4})-(\d{2})-(\d{2})$/.exec(s);if(!m)return null;[,y,mo,d]=m}const dt=new Date(y+'-'+mo+'-'+d+'T00:00:00Z');if(!Number.isFinite(dt.valueOf())||dt.toISOString().slice(0,10)!==y+'-'+mo+'-'+d||+y<1)return null;return d+'.'+mo+'.'+y;}
const isText=f=>f&&['text','multiline'].includes(f.type);
export function checkRules(fields,rules){
 if(!Array.isArray(rules)||rules.length>MAXRULES)fail('Maximal 200 Formularregeln.');
 const by=new Map();
 for(const r of rules){
  const f=fields.get(r?.name);if(!f||by.has(r.name)||!formats.includes(r.format)||typeof r.required!=='boolean')fail('Ungültige oder fehlende Regel für '+String(r?.name||'Feld'));
  if(!isText(f)&&r.format!=='text')fail('Format nur bei Textfeldern: '+r.name);
  if(r.decimals!=null&&(!Number.isInteger(r.decimals)||r.decimals<0||r.decimals>8))fail('Nachkommastellen müssen 0 bis 8 sein.');
  for(const k of ['min','max'])if(r[k]!=null&&(typeof r[k]!=='number'||!Number.isFinite(r[k])||Math.abs(r[k])>1e12||!['number','currency'].includes(r.format)))fail('Ungültige Zahlengrenze: '+r.name);
  if(r.min!=null&&r.max!=null&&r.min>r.max)fail('Minimum größer als Maximum: '+r.name);
  if(r.condition){const c=r.condition;if(!fields.has(c.source)||c.source===r.name||typeof c.equals!=='string'||c.equals.length>500)fail('Ungültige Pflichtfeld-Abhängigkeit: '+r.name);}
  if(r.calc){const c=r.calc;if(!isText(f)||f.readOnly||!operations.includes(c.op)||!isText(fields.get(c.a))||!isText(fields.get(c.b))||c.a===r.name||c.b===r.name||c.a===c.b||!['number','currency'].includes(r.format))fail('Ungültige Berechnung: '+r.name);}
  by.set(r.name,r);
 }
 const order=[],visiting=new Set(),done=new Set();
 function visit(n){if(visiting.has(n))fail('Kreisbezug in Berechnungen: '+n);if(done.has(n))return;visiting.add(n);const c=by.get(n)?.calc;if(c){visit(c.a);visit(c.b);order.push(n);}visiting.delete(n);done.add(n)}
 for(const n of by.keys())visit(n);
 return {by,order};
}
export function evaluateForm(fields,rules,provided=fieldValues(fields)){
 const {by,order}=checkRules(fields,rules),values=new Map(provided),errors=new Map(),calculated=new Set(order);
 for(const [name,f] of fields){if(!values.has(name))values.set(name,f.value);const v=values.get(name);
  if(f.readOnly&&!same(v,f.value))errors.set(name,'Schreibgeschütztes Feld.');
  if(f.type==='checkbox'?typeof v!=='boolean':f.multiple?!Array.isArray(v)||v.some(x=>typeof x!=='string'||!f.options.includes(x))||new Set(v).size!==v.length:typeof v!=='string'||(!isText(f)&&v!==''&&!f.options.includes(v)))errors.set(name,'Ungültiger Feldwert.');
 }
 // Normalize numeric source fields before downstream calculations use them.
 for(const [name,r] of by){if(calculated.has(name)||errors.has(name)||empty(values.get(name))||!['number','currency'].includes(r.format))continue;const n=number(values.get(name));if(!Number.isFinite(n)||(r.min!=null&&n<r.min)||(r.max!=null&&n>r.max)){errors.set(name,'Ungültige Zahl oder Zahl außerhalb des erlaubten Bereichs.');continue;}if(!fields.get(name).readOnly){const v=decimal(n,r.format==='currency'?2:r.decimals),rounded=number(v);if((r.min!=null&&rounded<r.min)||(r.max!=null&&rounded>r.max)){errors.set(name,'Gerundeter Wert außerhalb des erlaubten Bereichs.');continue;}values.set(name,v);}}
 for(const name of order){const r=by.get(name),c=r.calc,a=number(values.get(c.a)),b=number(values.get(c.b));if(errors.has(c.a)||errors.has(c.b)||!Number.isFinite(a)||!Number.isFinite(b)){values.set(name,'');errors.set(name,'Ungültiger oder fehlender Zahlenwert in '+c.a+' / '+c.b);continue;}try{const n=c.op==='sum'?a+b:c.op==='sub'?a-b:c.op==='mul'?a*b:c.op==='div'?a/b:c.op==='min'?Math.min(a,b):c.op==='max'?Math.max(a,b):a*b/100;values.set(name,decimal(n,r.format==='currency'?2:r.decimals))}catch(e){values.set(name,'');errors.set(name,b===0&&c.op==='div'?'Division durch null.':e.message)}}
 for(const [n,f] of fields){const r=by.get(n),v=values.get(n);if(errors.has(n))continue;
  const c=r?.condition,source=c?values.get(c.source):null,required=f.required||r?.required||(c&&(Array.isArray(source)?source.includes(c.equals):String(source??'')===c.equals));
  if(required&&empty(v)){errors.set(n,'Pflichtfeld ausfüllen.');continue;}if(empty(v))continue;
  if(r&&isText(f)){if(['number','currency'].includes(r.format)){const val=number(v);if(!Number.isFinite(val)){errors.set(n,'Gültige Zahl ohne Tausendertrennzeichen eingeben.');continue;}if((r.min!=null&&val<r.min)||(r.max!=null&&val>r.max)){errors.set(n,'Zahl außerhalb des erlaubten Bereichs.');continue;}const formatted=decimal(val,r.format==='currency'?2:r.decimals),rounded=number(formatted);if((r.min!=null&&rounded<r.min)||(r.max!=null&&rounded>r.max)){errors.set(n,'Gerundeter Wert außerhalb des erlaubten Bereichs.');continue;}if(!f.readOnly)values.set(n,formatted);}
   else if(r.format==='date'){const d=date(v);if(!d){errors.set(n,'Gültiges Datum als TT.MM.JJJJ oder JJJJ-MM-TT eingeben.');continue;}if(!f.readOnly)values.set(n,d);}
   else if(r.format==='email'&&!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)){errors.set(n,'Gültige E-Mail-Adresse eingeben.');continue;}
  }
  if(isText(f)&&f.maxLength!=null&&String(values.get(n)).length>f.maxLength)errors.set(n,'Maximal '+f.maxLength+' Zeichen.');
 }
 return {values,errors,calculated};
}
export function applyFormValues(fields,result){if(result.errors.size)fail('Formularfehler zuerst beheben.');for(const [n,f] of fields){const v=result.values.get(n);if(f.readOnly||same(v,f.value))continue;if(isText(f))f.field.setText(v||undefined);else if(f.type==='checkbox')v?f.field.check():f.field.uncheck();else if(empty(v))f.field.clear();else f.field.select(v);}}
export function importFormValues(fields,rules,payload){if(payload?.format!=='AlpinePDF-FormData-1'||!Array.isArray(payload.fields)||payload.fields.length>2000)fail('Ungültige AlpinePDF-Formulardatei.');const values=fieldValues(fields),seen=new Set(),computed=new Set(checkRules(fields,rules).order);for(const row of payload.fields){if(!row||typeof row.name!=='string'||seen.has(row.name)||!fields.has(row.name))fail('Unbekanntes oder doppeltes Feld: '+String(row?.name||''));seen.add(row.name);if(computed.has(row.name))continue;values.set(row.name,row.value);}return evaluateForm(fields,rules,values);}
export function exportFormData(fields){return JSON.stringify({format:'AlpinePDF-FormData-1',fields:[...fields].map(([name,f])=>({name,value:f.value}))},null,2);}
export function formCsv(fields){const cell=v=>{let s=Array.isArray(v)?v.join('; '):String(v??'');if(/^[\s]*[=+@-]|^[\t\r\n]/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"'};return '\uFEFFFeld;Wert\r\n'+[...fields].map(([n,f])=>cell(n)+';'+cell(f.value)).join('\r\n');}
