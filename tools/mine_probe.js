// 12/6 わたしの街・まとめて検索・保存・カレンダーを本番で押して撮る（node tools/mine_probe.js <出力> <トップURL> <街名> <府県>）
// 1つのトップにつき スマホ／PC × 昼／夜 = 4通り・1通り4ページほど（本番の回数を増やさない）
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [out,base,town,pref]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});const b=await chromium.launch();const log=[];
 for(const [vw,vh,dv] of [[390,844,'s'],[1280,900,'p']])for(const nt of ['d','n']){const k=dv+nt;
  const c=await b.newContext({viewport:{width:vw,height:vh},deviceScaleFactor:1});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message.slice(0,80)));
  const bad=[];p.on('response',r=>{if(/\/shin\/(mine|q)\.json/.test(r.url()))log.push(`${k} ${r.url().split('/').pop()} ${r.status()}`)});
  await p.addInitScript(([nt,town,pref])=>{try{localStorage.setItem('usagi_theme',nt==='n'?'night':'day');localStorage.setItem('tn_mine',JSON.stringify([town,pref]))}catch(e){}},[nt,town,pref]);
  try{await p.goto(base,{waitUntil:'networkidle',timeout:45000});await p.waitForTimeout(2000);
   const mn=await p.evaluate(()=>{const e=document.getElementById('smn');return e?e.innerText.replace(/\s+/g,' ').slice(0,140):'なし'});log.push(`${k} わたしの街: ${mn}`);
   const e1=await p.$('#smn');if(e1){await e1.scrollIntoViewIfNeeded();await p.waitForTimeout(400);await e1.screenshot({path:`${out}/${k}-1mine.png`})}
   await p.click('#sq input');await p.keyboard.type('クリスマス');await p.waitForTimeout(1500);
   const q=await p.evaluate(()=>{const r=document.querySelector('.sqr');return r?r.innerText.replace(/\s+/g,' ').slice(0,120):'なし'});log.push(`${k} 検索: ${q}`);
   const e2=await p.$('#sq');if(e2){await e2.screenshot({path:`${out}/${k}-2search.png`}).catch(()=>{})}
   const href=await p.evaluate(()=>{const a=document.querySelector('.sqi[href^="/o/"]');return a&&a.getAttribute('href')});
   if(href){await p.goto(new URL(href,base).href,{waitUntil:'networkidle',timeout:45000});await p.waitForTimeout(1500);
    const sv=await p.$('.svb');log.push(`${k} 1件 ${href} 保存ボタン${sv?'○':'×'} カレンダー${await p.$('.svc')?'○':'×'}`);
    if(sv){await sv.click();await p.waitForTimeout(300);const cs=await p.$('.svc summary');if(cs){await cs.click();await p.waitForTimeout(300)}
     await p.screenshot({path:`${out}/${k}-3save.png`})}
    await p.goto(base,{waitUntil:'networkidle',timeout:45000});await p.waitForTimeout(2000);
    const sd=await p.$('.svd');log.push(`${k} トップの保存したもの${sd?'○ '+(await sd.innerText()).replace(/\s+/g,' ').slice(0,80):'×'}`);
    if(sd){await sd.scrollIntoViewIfNeeded();await p.waitForTimeout(400);await sd.screenshot({path:`${out}/${k}-4saved.png`})}}
   log.push(`${k} はみ出し${await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth)} エラー${errs.length?errs.join('|'):'0'}`);
  }catch(e){log.push(`${k} 止まった ${e.message.slice(0,90)}`)}
  await c.close()}
 fs.writeFileSync(`${out}/log.txt`,log.join('\n')+'\n');console.log(log.join('\n'));await b.close()})();
