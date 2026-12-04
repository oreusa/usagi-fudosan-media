// 12/4 owner「下に下ろす時の背景スムーズじゃないの嫌」→ スクロール中のコマの遅れ（rAF の間隔）と、空の位置をコマ撮りで確かめる
// node tools/scroll_check.js <出力フォルダ>
const {chromium,devices}=require('playwright');const fs=require('fs');
const P=['/','/odekake','/fudosan-list','/okaimono','/kaiten'];const S=[['l','https://kansai.townnote.app'],['t','https://kanto.townnote.app']];
(async()=>{const out=process.argv[2];fs.mkdirSync(out,{recursive:true});const b=await chromium.launch();const rep=[];
for(const [rg,host] of S)for(const pg of P){const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1});
 await c.addInitScript(()=>{try{localStorage.setItem('usagi_owner','1')}catch(e){}});const p=await c.newPage();
 try{await p.goto(host+pg,{waitUntil:'networkidle',timeout:45000})}catch(e){}
 await p.waitForTimeout(2500);
 const r=await p.evaluate(async()=>{const d=[];let last=performance.now(),run=true;function f(t){d.push(t-last);last=t;if(run)requestAnimationFrame(f)}requestAnimationFrame(f);
  const s=document.getElementById('sora');const pos=[];
  for(let y=0;y<=1400;y+=20){window.scrollTo(0,y);await new Promise(r=>requestAnimationFrame(r));if(s&&y%200===0)pos.push([y,Math.round(s.getBoundingClientRect().top)])}
  run=false;d.sort((a,b)=>a-b);const n=d.length;return {frames:n,p50:Math.round(d[n>>1]),p95:Math.round(d[Math.floor(n*.95)]),max:Math.round(d[n-1]),
   long:d.filter(x=>x>34).length,sora:!!s,tl:CSS.supports('animation-timeline','scroll()'),pos}});
 for(const y of [0,400,900]){await p.evaluate(y=>window.scrollTo(0,y),y);await p.waitForTimeout(300);await p.screenshot({path:`${out}/${rg}${pg.replace(/\//g,'_')}-${y}.jpg`,type:'jpeg',quality:55})}
 rep.push({rg,pg,...r});console.log(JSON.stringify(rep[rep.length-1]));await c.close()}
fs.writeFileSync(out+'/report.json',JSON.stringify(rep,null,1));await b.close()})();
