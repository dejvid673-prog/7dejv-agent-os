#!/usr/bin/env node
// Bounded DOM projection for the existing Playwright runtime. No install or shared profiles.
import { createRequire } from 'node:module';
import { readFile, realpath, stat } from 'node:fs/promises';
import { resolve, relative, isAbsolute, extname } from 'node:path';
import { performance } from 'node:perf_hooks';
import { pathToFileURL } from 'node:url';
import assert from 'node:assert/strict';

const require = createRequire(import.meta.url);
const MAX_HTML = 4 * 1024 * 1024;
const MAX_OUTPUT = 256 * 1024;
const MAX_ROWS = 200;
const MAX_PAGES = 8;
const TIMEOUT = 10000;
const demoOrigin = 'https://books.toscrape.com';
function check(ok, message) { if (!ok) throw new Error(message); }
function selector(s) {
  check(typeof s === 'string' && s.length > 0 && s.length <= 256 && !s.includes('>>'), 'invalid CSS selector');
  return s;
}
export function validateSpec(spec) {
  check(spec && typeof spec === 'object' && !Array.isArray(spec), 'invalid spec');
  const row = selector(spec.row);
  const fields = spec.fields;
  check(Array.isArray(fields) && fields.length >= 1 && fields.length <= 8, 'invalid fields');
  const names = new Set();
  for (const f of fields) {
    check(f && typeof f === 'object' && /^[a-z][a-z0-9_]{0,31}$/.test(f.name) && !['constructor','prototype'].includes(f.name) && !names.has(f.name), 'invalid field name');
    names.add(f.name);
    selector(f.selector);
    check(f.attr === undefined || ['href','title','aria-label','content'].includes(f.attr) || (typeof f.attr === 'string' && /^data-[a-z0-9-]{1,48}$/.test(f.attr)), 'invalid attribute');
  }
  const minRows = spec.minRows ?? 1;
  check(Number.isInteger(minRows) && minRows >= 1 && minRows <= MAX_ROWS, 'invalid minimum rows');
  return {row, fields:fields.map(f=>({name:f.name,selector:f.selector,...(f.attr===undefined?{}:{attr:f.attr})})),minRows};
}
function bytes(x) { return Buffer.byteLength(JSON.stringify(x)); }
function bounded(value) { check(bytes(value) <= MAX_OUTPUT, 'output budget exceeded'); return value; }
function verifyRows(rows, spec) {
  check(Array.isArray(rows) && rows.length >= spec.minRows && rows.length <= MAX_ROWS,'unexpected row count');
  for (const row of rows) for (const f of spec.fields) {
    check(typeof row[f.name] === 'string' && row[f.name].length <= 1024 && row[f.name].length > 0,'missing, empty or oversized field');
  }
  return bounded(rows);
}
async function ready(page,spec) {
  await page.locator('css='+spec.row).nth(spec.minRows-1).waitFor({state:'attached',timeout:TIMEOUT});
}
// Uses one browser evaluation after a bounded readiness check.
// CSS selectors and attribute names are data, never injected JS code.
export async function project(page, input) {
  const spec = validateSpec(input);
  await ready(page,spec);
  const rows = await page.locator('css='+spec.row).evaluateAll((nodes, args)=>{
    if(nodes.length > args.maxRows || nodes.length < args.minRows) throw Error('unexpected row count');
    return nodes.map(node=>Object.fromEntries(args.fields.map(f=>{
      const match=node.querySelector(f.selector);
      const raw=match ? (f.attr ? match.getAttribute(f.attr) : match.textContent) : null;
      if(typeof raw!=='string' || raw.length>1024 || !raw.trim()) throw Error('missing, empty or oversized field');
      return [f.name,raw.trim()];
    })));
  },{...spec,maxRows:MAX_ROWS});
  return verifyRows(rows,spec);
}
// Same selectors/data as project, one locator call per field (reference implementation).
async function sequential(page,input) {
  const spec=validateSpec(input);
  await ready(page,spec);
  const loc=page.locator('css='+spec.row),count=await loc.count();
  check(count>=spec.minRows && count<=MAX_ROWS,'unexpected row count');
  const rows=[];
  for(let i=0;i<count;i++){
    const row={};
    for(const f of spec.fields){
      const field=loc.nth(i).locator('css='+f.selector).first();
      const raw=await (f.attr?field.getAttribute(f.attr,{timeout:TIMEOUT}):field.textContent({timeout:TIMEOUT}));
      check(typeof raw==='string' && raw.length<=1024,'invalid field');
      row[f.name]=raw.trim();
    }
    rows.push(row);
  }
  return verifyRows(rows,spec);
}
function getPlaywright(){
  // Only from a pre-reviewed, already installed package path or normal local dependency.
  const path=process.env.SEV_PLAYWRIGHT_MODULE || 'playwright';
  return {api:require(path), version:require(path+'/package.json').version};
}
async function session({online=false,js=false}={},fn) {
  const {api,version}=getPlaywright();
  const t=performance.now();
  const browser=await api.chromium.launch({channel:process.env.SEV_BROWSER_CHANNEL||'chrome',headless:true,chromiumSandbox:true,timeout:30000});
  const launchMs=performance.now()-t;
  try {
    const context=await browser.newContext({javaScriptEnabled:js,serviceWorkers:'block',acceptDownloads:false});
    try{
      // Offline snapshots: block all page requests. Online mode is ONLY the public
      // Books to Scrape sandbox; no cookies, credentials, forms, or arbitrary URLs.
      await context.route('**/*',async route=>{
        const req=route.request(),u=new URL(req.url());
        if(!online || u.origin!==demoOrigin || req.method()!=='GET') return route.abort();
        if(['image','font','media'].includes(req.resourceType()))return route.abort();
        let response;
        try{
          response=await route.fetch({maxRedirects:0,timeout:TIMEOUT});
          if(response.status()>=300 && response.status()<400) return await route.abort();
          await route.fulfill({response});
        }catch{await route.abort().catch(()=>{});}
        finally{if(response)await response.dispose().catch(()=>{});}
      });
      await context.routeWebSocket('**/*',ws=>ws.close());
      const page=await context.newPage();
      page.setDefaultTimeout(TIMEOUT);
      page.setDefaultNavigationTimeout(TIMEOUT);
      return await fn(page,{browser:browser.version(),playwright:version,launch_ms:Math.round(launchMs)});
    }finally{await context.close();}
  }finally{await browser.close();}
}
const sampleSpec={row:'.product',minRows:60,fields:[{name:'name',selector:'.name'},{name:'price',selector:'.price'},{name:'id',selector:'a',attr:'data-id'}]};
function fixture(n=60){
  return '<!doctype html><meta charset=utf-8><title>Fixture</title><main>'+Array.from({length:n},(_,i)=>
    '<article class="product"><a data-id="'+i+'"><span class="name">Sample '+i+'</span></a><span class="price">'+(100+i)+'</span><div>'+('irrelevant detail '.repeat(40))+'</div></article>').join('')+'</main>';
}
function percentile(values,p){const a=[...values].sort((a,b)=>a-b);return Math.round(a[Math.ceil(p*a.length)-1]*100)/100;}
function metrics(values){return {p50_ms:percentile(values,.5),p95_ms:percentile(values,.95),samples:values.map(v=>Math.round(v*100)/100)};}
async function bench(){
  return session({},async(page,env)=>{
    await page.setContent(fixture(),{waitUntil:'domcontentloaded'});
    // Warm up both implementations, then alternate order to limit ordering bias.
    const expected=await sequential(page,sampleSpec);
    assert.deepEqual(await project(page,sampleSpec),expected);
    const old=[],next=[];
    for(let i=0;i<5;i++){
      for(const [fn,target] of i%2?[ [project,next],[sequential,old] ]:[[sequential,old],[project,next]]){
        const t=performance.now();const result=await fn(page,sampleSpec);
        target.push(performance.now()-t);assert.deepEqual(result,expected);
      }
    }
    const a=metrics(old),b=metrics(next);
    const full=Buffer.byteLength(await page.content()),compact=bytes(expected);
    return {status:'PASS',...env,rows:expected.length,fields:sampleSpec.fields.length,repeats:5,
      sequential:a,batch:b,speedup_p50:Math.round(a.p50_ms/b.p50_ms*100)/100,
      browser_api_calls:{sequential:1+1+expected.length*sampleSpec.fields.length,batch:2},
      full_html_bytes:full,projection_json_bytes:compact,
      payload_reduction_percent:Math.round((1-compact/full)*10000)/100,
      correctness:'deep equality in every run',scope:'warm Chrome DOM extraction, synthetic fixture; launch and navigation excluded; no model/MCP/network comparison'};
  });
}
async function selftest(){
  const failures=[
    ()=>validateSpec({...sampleSpec,fields:[{name:'a',selector:'span'},{name:'a',selector:'a'}]}),
    ()=>validateSpec({...sampleSpec,fields:[{name:'a',selector:'span',attr:'value'}]}),
    ()=>validateSpec({...sampleSpec,row:'a >> span'}),
    ()=>validateSpec({...sampleSpec,minRows:201}),
    ()=>validateSpec({...sampleSpec,fields:[{name:'constructor',selector:'span'}]})
  ];
  failures.forEach(f=>assert.throws(f));
  return session({},async(page,env)=>{
    await page.setContent(fixture(),{waitUntil:'domcontentloaded'});
    const rows=await project(page,sampleSpec);
    assert.equal(rows.length,60);assert.equal(rows[0].id,'0');
    await assert.rejects(project(page,{...sampleSpec,fields:[{name:'missing',selector:'.missing'}]}));
    await page.setContent(fixture(201));
    await assert.rejects(project(page,{...sampleSpec,minRows:1}));
    await page.setContent('<article class="product"><span class="name">'+('x'.repeat(1025))+'</span></article>');
    await assert.rejects(project(page,{row:'.product',fields:[{name:'name',selector:'.name'}]}));
    await page.setContent('<script>window.executed=true</script><div class="product"><span class="name">safe</span></div>');
    assert.equal(await page.evaluate(()=>window.executed),undefined);
    // Browser scripting for the controlled Playwright projection still works.
    assert.deepEqual(await project(page,{row:'.product',fields:[{name:'name',selector:'.name'}]}),[{name:'safe'}]);
    return {status:'PASS',...env,checks:12,scope:'input validation, extraction, missing fields, row/field bounds, disabled page scripts'};
  });
}
async function readWithin(root,name,extensions,maxBytes){
  check(typeof name==='string' && !isAbsolute(name) && !name.includes(':') && !name.split(/[\\/]/).includes('..'),'invalid relative path');
  const path=await realpath(resolve(root,name)),rel=relative(root,path);
  check(rel && !isAbsolute(rel) && !rel.split(/[\\/]/).includes('..') && extensions.includes(extname(path).toLowerCase()),'path outside workspace or unsupported file');
  const meta=await stat(path);check(meta.isFile() && meta.size<=maxBytes,'file budget');
  const buffer=await readFile(path);check(buffer.length<=maxBytes,'file budget');
  return buffer.toString('utf8');
}
async function extract(rootArg,planName){
  const root=await realpath(rootArg);
  const plan=JSON.parse(await readWithin(root,planName,['.json'],65536));
  const spec=validateSpec(plan);
  check(Array.isArray(plan.files) && plan.files.length>=1 && plan.files.length<=MAX_PAGES && new Set(plan.files).size===plan.files.length,'invalid files');
  return session({},async(page,env)=>{
    const results=[];
    for(const file of plan.files){
      const html=await readWithin(root,file,['.html','.htm'],MAX_HTML);
      await page.setContent(html,{waitUntil:'domcontentloaded',timeout:TIMEOUT});
      results.push({file,rows:await project(page,spec)});
      bounded(results);
    }
    return bounded({status:'PASS',...env,pages:results.length,rows:results.reduce((n,x)=>n+x.rows.length,0),results,scope:'offline HTML snapshots only; script execution and page requests disabled'});
  });
}
async function demo(){
  const spec={row:'article.product_pod',minRows:20,fields:[{name:'title',selector:'h3 a',attr:'title'},{name:'price',selector:'.price_color'}]};
  return session({online:true},async(page,env)=>{
    const results=[];
    for(const url of [demoOrigin+'/',demoOrigin+'/catalogue/page-2.html']){
      const t=performance.now(),resp=await page.goto(url,{waitUntil:'domcontentloaded'});
      check(resp && resp.ok() && new URL(page.url()).origin===demoOrigin,'demo navigation failed');
      const rows=await project(page,spec);
      check(rows.length===20,'unexpected demo coverage');
      assert.deepEqual(await sequential(page,spec),rows);
      results.push({url,rows:rows.length,elapsed_ms:Math.round(performance.now()-t),first:rows[0],last:rows.at(-1)});
    }
    return {status:'PASS',...env,pages:results.length,rows:results.reduce((n,x)=>n+x.rows,0),results,scope:'public scraping sandbox, two GET pages, one browser session, resource filtering for this demo only; reference comparison included'};
  });
}
// Demonstrates batched navigation through a trusted, generated dynamic UI.
async function workflow(){
  return session({js:true},async(page,env)=>{
    await page.setContent('<!doctype html><main id="list"></main><button id="next">Next</button><script>'+
      'let current=0;const list=document.querySelector("#list");const next=document.querySelector("#next");'+
      'function render(){list.dataset.page=String(current);list.innerHTML=Array.from({length:20},(_,i)=>'+
      '\'<article class="product"><a data-id="\'+(current*20+i)+\'"><span class="name">Sample \'+(current*20+i)+\'</span></a><span class="price">\'+(100+current*20+i)+\'</span></article>\').join("");next.disabled=current===2;}'+
      'next.onclick=()=>{next.disabled=true;setTimeout(()=>{current++;render()},40)};render();</script>',
      {waitUntil:'domcontentloaded'});
    const spec={...sampleSpec,minRows:20};
    const all=[],t=performance.now();
    for(let i=0;i<3;i++){
      await page.locator('css=#list[data-page="'+i+'"]').waitFor({state:'attached',timeout:TIMEOUT});
      const rows=await project(page,spec);
      check(rows.length===20,'unexpected page coverage');
      assert.deepEqual(rows.map(x=>x.id),Array.from({length:20},(_,j)=>String(i*20+j)));
      all.push(...rows);
      if(i<2)await page.locator('css=#next').click({timeout:TIMEOUT});
    }
    assert.equal(new Set(all.map(x=>x.id)).size,60);
    assert.equal(await page.locator('css=#next').isDisabled(),true);
    return {status:'PASS',...env,pages:3,rows:all.length,elapsed_ms:Math.round(performance.now()-t),
      click_actions:2,scope:'trusted synthetic dynamic UI, one process, one browser, explicit page-state waits; no external actions'};
  });
}
async function main(){
  const [cmd,...args]=process.argv.slice(2);
  check(['bench','selftest','extract','demo','workflow'].includes(cmd),'usage: browser_batch.mjs bench|selftest|demo|workflow|extract ROOT PLAN.json');
  check(args.length===(cmd==='extract'?2:0),'invalid arguments');
  const result=await (cmd==='bench'?bench():cmd==='selftest'?selftest():cmd==='demo'?demo():cmd==='workflow'?workflow():extract(...args));
  console.log(JSON.stringify(result));
}
if(process.argv[1] && import.meta.url===pathToFileURL(resolve(process.argv[1])).href){
  main().catch(e=>{console.error(JSON.stringify({status:'HOLD',error_type:e.name,reason:String(e.message).split('\n')[0].slice(0,200)}));process.exitCode=2;});
}
