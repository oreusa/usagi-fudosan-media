// 12/6 本番の数ページだけを詳しく見る（全部押す点検 tapall で ✕ が出たのに手元で再現しない時）。数ページだけなので Cloudflare の回数はほぼ使わない。
// node tools/livetest/probe.js <出力フォルダ> <URL...>   各URLをスマホとPCで開き、下のバーの並び・押した先・夜切替のエラー（どこで出たか）・読み込んだ部品を書き、写真を撮る
const {chromium,devices}=require('playwright');const fs=require('fs');
const [out,...urls]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
(async()=>{const b=await chromium.launch();const rep=[];
 for(const v of ['sp','pc'])for(const u of urls){
  const ctx=await b.newContext(v==='sp'?{...devices['iPhone 13']}:{viewport:{width:1366,height:860}});
  await ctx.addInitScript(()=>{try{localStorage.setItem('usagi_owner','1')}catch(e){}});
  const p=await ctx.newPage();const er=[];p.on('pageerror',e=>er.push(String(e.message)+' @ '+String(e.stack||'').split('\n').slice(1,4).join(' | ')));
  const r={u,v};try{const x=await p.goto(u,{waitUntil:'load',timeout:45000});r.st=x&&x.status();await p.waitForTimeout(2500);
   r.scripts=await p.evaluate(()=>[...document.scripts].map(s=>s.src.replace(location.origin,'')).filter(Boolean));
   r.html=await p.evaluate(()=>document.documentElement.className);
   r.nav=await p.evaluate(()=>[...document.querySelectorAll('#nav a,#nav button')].map(x=>{const q=x.getBoundingClientRect();const h=document.elementFromPoint(q.x+q.width/2,q.y+q.height/2);return {t:x.textContent.trim(),x:Math.round(q.x),y:Math.round(q.y),w:Math.round(q.width),h:Math.round(q.height),own:!!(h&&x.contains(h)),hit:h?h.outerHTML.slice(0,160):''}}));
   r.navHtml=await p.evaluate(()=>{const n=document.getElementById('nav');return n?n.outerHTML.slice(0,1500):''});
   await p.screenshot({path:`${out}/${v}_${u.replace(/[^a-z0-9]+/gi,'_').slice(-40)}_1.png`});
   const tg=p.locator('#tg').first();if(await tg.count()){await tg.click().catch(e=>er.push('click '+e.message.slice(0,80)));await p.waitForTimeout(1500);await p.screenshot({path:`${out}/${v}_${u.replace(/[^a-z0-9]+/gi,'_').slice(-40)}_2.png`})}
  }catch(e){er.push('goto '+String(e.message).slice(0,100))}
  r.er=er;rep.push(r);await ctx.close()}
 fs.writeFileSync(out+'/probe.json',JSON.stringify(rep,null,1));await b.close()})();
