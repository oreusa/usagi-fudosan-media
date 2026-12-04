// 12/4 owner「全部、2000くらい競合みて勝ってこい」：競合のページをスマホの幅で撮る（1画面目〜3画面）。結果は shots/kyougou/<name>/
const {chromium,devices}=require('playwright');const fs=require('fs');
(async()=>{const [list,out]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});const U=JSON.parse(fs.readFileSync(list,'utf8'));
const b=await chromium.launch();const rep={};
for(const [k,u] of Object.entries(U)){const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1,locale:'ja-JP'});const p=await c.newPage();
 try{await p.goto(u,{waitUntil:'domcontentloaded',timeout:30000});await p.waitForTimeout(3500);
  await p.evaluate(async()=>{for(let y=0;y<2600;y+=500){scrollTo(0,y);await new Promise(r=>setTimeout(r,200))}scrollTo(0,0)});await p.waitForTimeout(800);
  const m=await p.evaluate(()=>{const H=innerHeight;const im=[...document.images].filter(i=>{const r=i.getBoundingClientRect();return r.width>=60&&r.height>=40&&i.naturalWidth>0});
   return {title:document.title,h:document.body.scrollHeight,img:im.length,imgTop3:im.filter(i=>i.getBoundingClientRect().top<H*3).length,links:document.links.length,
     h1:(document.querySelector('h1')||{}).innerText||'',fonts:[...new Set([...document.querySelectorAll('h1,h2,p,a')].slice(0,60).map(e=>getComputedStyle(e).fontSize))].slice(0,8)}});
  rep[k]={u,...m};
  await p.screenshot({path:`${out}/${k}.jpg`,type:'jpeg',quality:55,clip:{x:0,y:0,width:390,height:Math.min(2532,m.h)}});
 }catch(e){rep[k]={u,err:String(e).slice(0,120)}}
 await c.close()}
fs.writeFileSync(`${out}/report.json`,JSON.stringify(rep,null,1));await b.close()})();
