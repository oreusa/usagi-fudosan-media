// 12/4 申し込み・問い合わせを本番で最後まで押して確かめる（送る所＝moushikomi-send・formsubmit は横取りして本当には送らない）
// node tools/form_check.js <出力フォルダ>
const {chromium}=require('playwright');const fs=require('fs');
const SITES=[['l','https://kansai.townnote.app'],['t','https://kanto.townnote.app']];
// 入口：表紙・家と土地・いくら・売る前に・実家 から申し込みへ行けるか（リンクを押して着くか）
const ENTRY=['/','/fudosan-list','/ikura','/uru','/jikka/','/machi/osaka-01','/machi/chiba-01'];
(async()=>{const out=process.argv[2];fs.mkdirSync(out,{recursive:true});const b=await chromium.launch();const rep=[];
for(const [rg,host] of SITES){for(const [dv,w,h] of [['sp',390,844],['pc',1280,800]]){
 const c=await b.newContext({viewport:{width:w,height:h}});
 await c.addInitScript(()=>{try{localStorage.setItem('usagi_owner','1')}catch(e){}});
 const sent=[];
 await c.route(/moushikomi-send|formsubmit\.co|\/contact-send|toiawase/,async r=>{sent.push({u:r.request().url().replace(/ajax\/.*/,'ajax/…'),b:(r.request().postData()||'').slice(0,300)});
   if(/formsubmit/.test(r.request().url()))await r.fulfill({status:200,contentType:'application/json',body:'{"success":"true"}'});else await r.fulfill({status:200,body:'ok'})});
 const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(String(e).slice(0,160)));
 // 入口のリンク
 const ent=[];
 for(const e of ENTRY){if(rg==='l'&&e.includes('chiba'))continue;if(rg==='t'&&e.includes('osaka'))continue;
  try{await p.goto(host+e,{waitUntil:'domcontentloaded',timeout:40000});await p.waitForTimeout(1500);
   const ls=await p.$$eval('a[href*="moushikomi"]',a=>a.map(x=>({h:x.getAttribute('href'),t:(x.innerText||'').trim().slice(0,30),v:!!(x.offsetWidth||x.offsetHeight)})));
   ent.push({page:e,links:ls.length,visible:ls.filter(x=>x.v).length,first:ls.filter(x=>x.v)[0]||null});}catch(x){ent.push({page:e,err:String(x).slice(0,100)})}}
 // 申し込み：まず空で押す→エラーが出るか、次に全部書いて押す→ありがとうが出るか
 const r={rg,dv,ent,steps:[]};
 for(const q of ['/moushikomi','/moushikomi?lite=1']){
  await p.goto(host+q,{waitUntil:'domcontentloaded',timeout:40000});await p.waitForTimeout(1500);
  await p.screenshot({path:`${out}/${rg}-${dv}${q.includes('lite')?'-lite':''}-0.jpg`,fullPage:true,type:'jpeg',quality:60});
  const has=await p.$('#mf');if(!has){r.steps.push({q,err:'フォームが無い'});continue}
  const diag=await p.evaluate(()=>['nm','em','pl','ag','sb'].map(i=>{const e=document.getElementById(i);if(!e)return i+':なし';const r=e.getBoundingClientRect(),cs=getComputedStyle(e);return i+':'+Math.round(r.width)+'x'+Math.round(r.height)+' '+cs.display+'/'+cs.visibility+(e.disabled?' disabled':'')+(e.readOnly?' ro':'')}));
  const st={q,diag};r.steps.push(st);
  try{
  await p.click('#sb',{timeout:8000});await p.waitForTimeout(400);st.emptyErr=await p.textContent('#er');
  // 12/4 いまの形はお名前が「ほかにも書く」の中（書かなくても送れる）。見える時だけ書く
  if(await p.locator('#nm').isVisible().catch(()=>false)&&await p.locator('#nm').isEditable().catch(()=>false))await p.fill('#nm','テスト 点検',{timeout:3000}).catch(()=>{});
  st.nameField=await p.locator('#nm').isVisible().catch(()=>false);
  await p.fill('#em','test@example.com',{timeout:8000});await p.fill('#pl',rg==='l'?'大阪府吹田市':'神奈川県横浜市',{timeout:8000});
  for(const n of ['want','kind']){const x=await p.$(`input[name="${n}"]`);if(x&&await x.isVisible())await x.check()}
  const ag=await p.$('#ag');if(ag)await ag.check();
  await p.click('#sb');await p.waitForTimeout(2500);
  const done=await p.$eval('#done',d=>getComputedStyle(d).display!=='none').catch(()=>false);
  await p.screenshot({path:`${out}/${rg}-${dv}${q.includes('lite')?'-lite':''}-1.jpg`,fullPage:false,type:'jpeg',quality:60});
  Object.assign(st,{done,er:await p.textContent('#er').catch(()=>''),sent:sent.splice(0).map(s=>s.u)});
  }catch(x){st.err=String(x).split('\n')[0].slice(0,200);await p.screenshot({path:`${out}/${rg}-${dv}${q.includes('lite')?'-lite':''}-err.jpg`,fullPage:false,type:'jpeg',quality:60}).catch(()=>{})}
 }
 r.errs=errs;rep.push(r);console.log(JSON.stringify(r));await c.close();}}
fs.writeFileSync(out+'/report.json',JSON.stringify(rep,null,1));await b.close();})();
