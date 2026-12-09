// 12/9 owner「HPまた変なの一瞬写ったり重い」「動かしてもバグる」：読み込み中・スクロール中・操作中を全コマ撮る（CDP screencast）＋ずれ（CLS の元）・重い処理・部品の重さを書く
// node tools/livetest/flicker.js <出力> <URL...>
const {chromium,devices}=require('playwright');const fs=require('fs');
const [out,...urls]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const slug=u=>u.replace(/^https?:\/\//,'').replace(/[^a-z0-9]+/gi,'_').slice(0,50);
(async()=>{const b=await chromium.launch();const rep=[];
for(const v of ['sp','pc'])for(const u of urls){
 const ctx=await b.newContext(v==='sp'?{...devices['iPhone 13']}:{viewport:{width:1366,height:860}});
 if(process.env.OVR){for(const f of ['shin.js','sora.js','look.js','odekake.js','shin.css','list.js','ie.js','kau.js']){await ctx.route(new RegExp('/shin/'+f.replace('.','\\.')+'(\\?|$)'),rt=>rt.fulfill({status:200,contentType:f.endsWith('.css')?'text/css':'application/javascript',body:fs.readFileSync(process.env.OVR+'/'+f)}))}}
 await ctx.addInitScript(()=>{try{localStorage.setItem('usagi_owner','1')}catch(e){}
  window.__ls=[];window.__lt=[];window.__lcp=[];window.__mut=[];
  try{new PerformanceObserver(l=>{for(const e of l.getEntries()){window.__ls.push({t:Math.round(e.startTime),v:+e.value.toFixed(4),src:(e.sources||[]).map(s=>{const n=s.node;return n?(n.nodeName+(n.id?'#'+n.id:'')+(n.className&&typeof n.className=='string'?'.'+n.className.trim().split(/\s+/).join('.'):'')):'?'}).slice(0,4)})}}).observe({type:'layout-shift',buffered:true})}catch(e){}
  try{new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lt.push({t:Math.round(e.startTime),d:Math.round(e.duration)})}).observe({type:'longtask',buffered:true})}catch(e){}
  try{new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lcp.push({t:Math.round(e.startTime),el:e.element?(e.element.nodeName+'.'+(e.element.className||'')).slice(0,60):''})}).observe({type:'largest-contentful-paint',buffered:true})}catch(e){}
 });
 const p=await ctx.newPage();const er=[];p.on('pageerror',e=>er.push(String(e.message).slice(0,200)));p.on('console',m=>{if(m.type()==='error')er.push('console '+m.text().slice(0,160))});
 const cdp=await ctx.newCDPSession(p);
 if(v==='sp'){await cdp.send('Emulation.setCPUThrottlingRate',{rate:4});await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:150,downloadThroughput:1.6e6/8*4,uploadThroughput:750e3/8})}
 const dir=`${out}/${v}_${slug(u)}`;fs.mkdirSync(dir,{recursive:true});
 let t0=Date.now(),phase='load',n=0;const frames=[];
 cdp.on('Page.screencastFrame',async f=>{const ms=Date.now()-t0;const name=`${phase}_${String(ms).padStart(5,'0')}.jpg`;fs.writeFileSync(`${dir}/${name}`,Buffer.from(f.data,'base64'));frames.push(name);n++;try{await cdp.send('Page.screencastFrameAck',{sessionId:f.sessionId})}catch(e){}});
 await cdp.send('Page.startScreencast',{format:'jpeg',quality:45,maxWidth:v==='sp'?390:900,maxHeight:v==='sp'?844:560,everyNthFrame:1});
 const r={u,v};
 try{const x=await p.goto(u,{waitUntil:'load',timeout:60000});r.st=x&&x.status();r.load=Date.now()-t0;await p.waitForTimeout(3500);
  r.paint=await p.evaluate(()=>performance.getEntriesByType('paint').map(e=>[e.name,Math.round(e.startTime)]));
  r.res=await p.evaluate(()=>performance.getEntriesByType('resource').map(e=>({n:e.name.replace(location.origin,'').slice(0,90),t:e.initiatorType,kb:Math.round((e.transferSize||0)/1024),d:Math.round(e.duration),s:Math.round(e.startTime)})).sort((a,b)=>b.kb-a.kb));
  r.dom=await p.evaluate(()=>({nodes:document.getElementsByTagName('*').length,h:document.documentElement.scrollHeight,cls:document.documentElement.className}));
  // スクロール
  phase='scroll';t0=Date.now();
  const geo=()=>p.evaluate(()=>{const o={y:Math.round(scrollY),H:document.documentElement.scrollHeight};for(const q of ['#st','#bar','#chips','.cnt','#grid','#sent','.bar.m2b','#sora','header','.ix']){const e=document.querySelector(q);if(e){const r=e.getBoundingClientRect();o[q]=[Math.round(r.top+scrollY),Math.round(r.height),getComputedStyle(e).position[0]]}}o.cls=document.documentElement.className.split(' ').filter(c=>/st|kf|sow|sorv/.test(c)).join(',');const b=document.getElementById('bar');if(b){o.barc=b.className;o.mb=getComputedStyle(b).marginBottom;o.mbi=b.style.marginBottom;const s=document.getElementById('seg');o.seg=s?[s.offsetHeight,getComputedStyle(s).display]:null}return o}).catch(e=>String(e));
  r.geo=[];r.geo.push(await geo());
  for(let i=0;i<8;i++){await p.mouse.wheel(0,v==='sp'?500:700);await p.waitForTimeout(250);r.geo.push(await geo())}
  for(let i=0;i<8;i++){await p.mouse.wheel(0,-(v==='sp'?500:700));await p.waitForTimeout(150);r.geo.push(await geo())}
  await p.waitForTimeout(600);r.geo.push(await geo());
  await p.waitForTimeout(800);
  // MENU を押す
  phase='menu';t0=Date.now();
  const m=p.locator('#nav button, #nav a').filter({hasText:/MENU|メニュー/}).first();
  if(await m.count()){await m.click({timeout:4000}).catch(e=>er.push('menu '+e.message.slice(0,80)));await p.waitForTimeout(1500);await p.keyboard.press('Escape');await p.waitForTimeout(600)} else r.nomenu=1;
  // 昼夜
  phase='tg';t0=Date.now();
  const tg=p.locator('#tg').first();if(await tg.count()){await tg.click({timeout:4000}).catch(e=>er.push('tg '+e.message.slice(0,80)));await p.waitForTimeout(1500);await tg.click({timeout:4000}).catch(()=>{});await p.waitForTimeout(1200)}
  // 最初のリンク（ページ内のカード）へ移る
  phase='nav';t0=Date.now();
  const card=p.locator('main a[href^="/"], #main a[href^="/"]').first();
  if(await card.count()){r.navTo=await card.getAttribute('href');await card.click({timeout:4000}).catch(e=>er.push('nav '+e.message.slice(0,80)));await p.waitForTimeout(3500)}
  r.ls=await p.evaluate(()=>window.__ls).catch(()=>[]);r.lt=await p.evaluate(()=>window.__lt).catch(()=>[]);r.lcp=await p.evaluate(()=>window.__lcp).catch(()=>[]);
 }catch(e){er.push('goto '+String(e.message).slice(0,120))}
 await cdp.send('Page.stopScreencast').catch(()=>{});
 r.frames=n;r.er=er;rep.push(r);await ctx.close()}
fs.writeFileSync(out+'/flicker.json',JSON.stringify(rep,null,1));await b.close()})();
