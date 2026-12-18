from pathlib import Path
import sys,re,hashlib
root=Path(sys.argv[1]);assets=root/'assets';js=next(assets.glob('index-*-0155.js'));css=next(assets.glob('index-*-0155.css'));sw=root/'sw.js';html=root/'index.html';s=js.read_text()
a='const scale=Math.max(.78,Math.min(1.05,available/1500,Math.max(.78,window.innerHeight/850)));'
b='const scale=Math.max(.64,Math.min(1.05,available/1500,Math.max(.72,window.innerHeight/850)));'
assert s.count(a)==1;s=s.replace(a,b)
s=s.replace('`0.1.55`','`0.1.56`').replace('"Version 0.1.55"','"Version 0.1.56"');js.write_text(s)
css.write_text(css.read_text()+'''
@media screen{
 /* Stable chrome: equal physical ribbon height regardless of active register. */
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]):not([hidden]){
  --alp-row:23px; --alp-group-footer:16px;
  box-sizing:border-box; height:calc(108px * var(--alp-ribbon-scale,1) + 6px);
  min-height:calc(108px * var(--alp-ribbon-scale,1) + 6px);
  max-height:calc(108px * var(--alp-ribbon-scale,1) + 6px);
  padding:3px 4px 2px;align-items:stretch;justify-content:flex-start!important;
 }
 /* All groups share any surplus width. Their intrinsic minimum remains scrollable on narrow screens. */
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"])>.writer-group{
  flex:1 0 auto!important;max-inline-size:none!important;min-inline-size:max-content!important;
  box-sizing:border-box;align-items:stretch;justify-content:space-between;
  padding:2px 6px;gap:2px;
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"])>.writer-ribbon-display{flex:0 0 24px!important;margin-inline-start:0;align-self:end}
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]) .writer-group-label{align-self:center;white-space:nowrap;line-height:16px;min-height:16px;font-size:11px}
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]) .writer-group-controls{justify-content:center;max-width:none}
 /* Three rows; new columns are allocated instead of increasing the ribbon height. */
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]):not([data-writer-tab="Start"]) .writer-group-controls{
  display:grid!important;grid-auto-flow:column!important;
  grid-template-rows:repeat(3,var(--alp-row))!important;grid-template-columns:none!important;
  grid-auto-columns:max-content;grid-auto-rows:var(--alp-row);
  gap:2px 5px;align-items:stretch;align-content:start;justify-content:space-evenly;
  min-height:73px;max-height:73px;
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]):not([data-writer-tab="Start"]) .writer-group-controls>:not([popover]){
  grid-column:auto!important;grid-row:auto!important;min-width:0;min-height:0;
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]):not([data-writer-tab="Start"]) .writer-group-controls>:is(.alp-large,.alp-design-card){
  grid-row:span 3!important;min-height:0;
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab="Einfügen"] .alp-compact-insert-group .writer-group-controls>.alp-large{grid-row:span 2!important}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Layout"] .writer-group-controls>.writer-layout-fields{
  grid-row:span 3!important;align-content:start;grid-template-columns:repeat(2,max-content);gap:4px 8px
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab="Layout"] .writer-layout-fields input{min-height:23px;height:23px;font-size:12px}
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]):not([data-writer-tab="Start"]) .writer-group-controls>button:not(.alp-large):not(.alp-design-card){
  height:23px;white-space:nowrap;max-width:none;line-height:1.15;display:flex;align-items:center;justify-content:flex-start;padding:1px 5px;gap:4px;font-size:12px
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab]:not([data-writer-tab="Datei"]):not([data-writer-tab="Start"]) .writer-group-controls>button:not(.alp-large) .writer-tile-icon{flex:0 0 16px;font-size:16px;line-height:1}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Start"] .writer-group-controls select{height:28px;min-height:28px;line-height:1.15;padding:2px 6px;font-size:12px}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Start"] .writer-group[data-group="Ausgabe"] .writer-group-controls{width:100%;align-self:stretch}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Start"] .start-output-tools{width:100%}
 /* In an unusually sparse register use the available width rather than a tall narrow list. */
 .suite.suite-writer .writer-toolbar[data-writer-tab="Hilfe"] .writer-group-controls{
  grid-template-rows:repeat(3,var(--alp-row))!important;grid-auto-columns:minmax(max-content,1fr);justify-items:center
 }
 .suite.suite-writer .writer-toolbar[data-writer-tab="Hilfe"] .writer-group-controls>.alp-large{grid-column:1!important;grid-row:span 3!important}
 .suite.suite-writer .writer-toolbar[data-writer-tab="Hilfe"] .writer-group-controls>button:not(.alp-large){grid-row:span 3!important;align-self:center}
}
''')
renames={p.name:p.name.replace('-0155.','-0156.') for p in (js,css)}
for p in list(assets.glob('*.js'))+list(assets.glob('*.css'))+[html,sw]:
 data=p.read_text();new=data
 for a,b in renames.items():new=new.replace(a,b)
 if new!=data:p.write_text(new)
for p in (js,css):p.rename(p.with_name(renames[p.name]))
sw.write_text(re.sub(r"(const cacheName = prefix \+ ')[^']+(')",lambda m:m[1]+"writer-features-0156-"+hashlib.sha256(s.encode()).hexdigest()[:10]+m[2],sw.read_text()))
