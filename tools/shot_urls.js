// 12/5 足した・直した所を本番で撮る：URLごとに スマホ(390)とPC(1280)×昼夜。横にはみ出し・壊れた絵・押せない入口を log に
// node tools/shot_urls.js <出力フォルダ> <URL...>
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [out,...urls]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});const b=await chromium.launch();const log=[];
 for(const [i,u] of urls.entries())for(const [vw,vh,dv] of [[390,844,'s'],[1280,900,'p']])for(const nt of ['d','n']){
  const p=await b.newPage({viewport:{width:vw,height:vh},deviceScaleFactor:1});
  await p.addInitScript(([nt])=>{try{localStorage.setItem('usagi_theme',nt==='n'?'night':'day')}catch(e){}},[nt]);
  try{await p.goto(u,{waitUntil:'networkidle',timeout:45000})}catch(e){log.push(`${i} ${u} ${dv}${nt} 開けない ${e.message.slice(0,60)}`);await p.close();continue}
  await p.waitForTimeout(1500);
  await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,120))}scrollTo(0,0)});await p.waitForTimeout(600);
  const m=await p.evaluate(()=>({over:document.documentElement.scrollWidth-innerWidth,broken:[...document.querySelectorAll('img')].filter(i=>i.offsetParent&&i.complete&&!i.naturalWidth).map(i=>i.src.slice(0,90)),
    ny:!!document.getElementById('nxny'),fkn:!!document.getElementById('fkn'),title:document.title.slice(0,40),h:document.documentElement.scrollHeight}));
  log.push(`${i} ${dv}${nt} ${u} はみ出し${m.over} 壊れた絵${m.broken.length}${m.broken.length?'['+m.broken.join(' ')+']':''} 年末年始${m.ny?'○':'-'} 府県${m.fkn?'○':'-'} 高さ${m.h} ${m.title}`);
  await p.screenshot({path:`${out}/${i}-${dv}${nt}.png`,fullPage:true});
  // 新しく足した所だけを大きく
  for(const sel of ['#nxny','#fkn']){const e=await p.$(sel);if(e){await e.scrollIntoViewIfNeeded();await e.screenshot({path:`${out}/${i}-${dv}${nt}-${sel.slice(1)}.png`}).catch(()=>{})}}
  await p.close()}
 fs.writeFileSync(`${out}/log.txt`,log.join('\n')+'\n');console.log(log.join('\n'));await b.close()})();
