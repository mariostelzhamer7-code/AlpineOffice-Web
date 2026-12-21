const {readFileSync,existsSync}=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const root=process.argv[2]||'test-build-0179',scope='https://example.test/AlpineOffice-Web/',handlers={},cache=new Map();
const c={addAll:async requests=>{for(const r of requests){const path=new URL(r.url).pathname.slice('/AlpineOffice-Web/'.length);assert(existsSync(root+'/'+path));cache.set(r.url,readFileSync(root+'/'+path));}},match:async key=>cache.get(typeof key==='string'?key:key.url)};
let offline=false,claimed=false,updates=0;
const self={registration:{scope,update:async()=>{updates++;if(offline)throw Error('offline')}},addEventListener:(name,fn)=>handlers[name]=fn,skipWaiting:async()=>{},clients:{claim:async()=>{claimed=true}}};
const ctx={self,URL,Request,caches:{open:async()=>c,keys:async()=>[],delete:async()=>true,match:c.match},fetch:async()=>{throw Error('network unavailable')}};vm.runInNewContext(readFileSync(root+'/sw.js','utf8'),ctx);
(async()=>{for(const name of ['install','activate']){let done;handlers[name]({waitUntil:p=>done=p});await done}assert(claimed);offline=true;
async function request(url,mode){let response,update;handlers.fetch({request:{url,method:'GET',mode},respondWith:p=>response=p,waitUntil:p=>update=p});if(update)await update;return response}
const html=await request(scope+'?v=0.1.73','navigate');assert(html.toString().includes('-0179.js'));assert(updates===1);
for(const key of cache.keys()){const cached=await request(key,'cors');assert(cached?.length,key)}console.log('PASS simulated network failure: cached navigation and all '+cache.size+' assets returned; update failure tolerated')})().catch(err=>{console.error(err);process.exit(1)});
