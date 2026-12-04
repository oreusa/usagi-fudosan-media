// 12/4 owner「夜に変えて朝に戻したらバグる・昔のグラデーションの背景が残ってる？」→ 昼→夜→昼を本番で押して撮る
const {chromium,devices}=require('playwright');const fs=require('fs');
const P=['/','/odekake','/fudosan-list','/okaimono','/kaiten'];const S=[['l','https://kansai.townnote.app'],['t','https://kanto.townnote.app']];
(async()=>{const out=process.argv[2];fs.mkdirSync(out,{recursive:true});const b=await chromium.launch();const rep=[];
for(const [rg,host] of S)for(const pg of P){const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1});
 await c.addInitScript(()=>{try{localStorage.setItem('usagi_owner','1');localStorage.setItem('usagi_theme','day')}catch(e){}});const p=await c.newPage();
 try{await p.goto(host+pg,{waitUntil:'networkidle',timeout:45000})}catch(e){}
 await p.waitForTimeout(2000);const nm=`${rg}${pg.replace(/\//g,'_')}`;const st=async t=>{await p.screenshot({path:`${out}/${nm}-${t}.jpg`,type:'jpeg',quality:55});
  return await p.evaluate(()=>({cls:document.documentElement.className,lkbg:!!document.querySelector('.lk-bg'),lkbgVis:(()=>{const e=document.querySelector('.lk-bg');return e?getComputedStyle(e).display+'/'+getComputedStyle(e).opacity:''})(),
   sora:(()=>{const s=document.getElementById('sora');return s?s.children.length+':'+getComputedStyle(s).display:''})(),htmlBg:getComputedStyle(document.documentElement).backgroundColor+'|'+getComputedStyle(document.documentElement).backgroundImage.slice(0,60),bodyBg:getComputedStyle(document.body).backgroundColor+'|'+getComputedStyle(document.body).backgroundImage.slice(0,60)}))};
 const r={rg,pg,s:{}};r.s.day0=await st('0day');
 await p.click('#tg').catch(e=>r.err='no #tg');await p.waitForTimeout(400);r.s.night_04=await st('1night-0.4s');await p.waitForTimeout(1600);r.s.night=await st('2night');
 await p.click('#tg').catch(()=>{});await p.waitForTimeout(400);r.s.day_04=await st('3day-0.4s');await p.waitForTimeout(1600);r.s.day=await st('4day');
 await p.evaluate(()=>window.scrollTo(0,700));await p.waitForTimeout(600);r.s.dayScroll=await st('5day-scroll');
 rep.push(r);console.log(JSON.stringify(r));await c.close()}
fs.writeFileSync(out+'/report.json',JSON.stringify(rep,null,1));await b.close()})();
