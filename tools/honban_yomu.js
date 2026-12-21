// 12/12 本番読み（owner 12/11 23:46「いいきれないなら いまから仕組み探していけ」）
// 本番のページを本物のブラウザで開き、JS が動いた後に「お客さんに見える字」を書き出す → hen.py・ana.py が同じ決まりで数える。
// 一覧（1段のURL）は毎回全部、1件ページは回ごとに違う組（日付と時刻で回す）＝数日で全部を通る。
// node tools/honban_yomu.js <出力フォルダ> <https://サイト> <名前> [1件ページの数]
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');const crypto=require('crypto');
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
async function sm(u,d=0){try{const t=await (await fetch(u)).text();const locs=[...t.matchAll(/<loc>\s*([^<\s]+)\s*<\/loc>/g)].map(m=>m[1]);
  if(/<sitemapindex/.test(t)&&d<2){let a=[];for(const l of locs)a=a.concat(await sm(l,d+1));return a}return locs}catch(e){return []}}
(async()=>{const [out,base,name,nArg]=process.argv.slice(2);const N=+(nArg||70);fs.mkdirSync(out,{recursive:true});
 let urls=[...new Set((await sm(base+'/sitemap.xml')).filter(u=>u.startsWith(base)))];
 const seed=new Date().toISOString().slice(0,13);
 const one=urls.filter(u=>new URL(u).pathname.split('/').filter(Boolean).length<=1).slice(0,90);
 const deep=urls.filter(u=>!one.includes(u)).map(u=>[crypto.createHash('sha1').update(seed+u).digest('hex'),u]).sort().slice(0,N).map(x=>x[1]);
 const todo=[base+'/',...one,...deep].filter((u,i,a)=>a.indexOf(u)===i);const log=[`# ${new Date().toISOString()} ${name} サイトマップ${urls.length}本・読むのは${todo.length}枚`];
 if(urls.length<20)log.push(`× 本番（${name}）サイトマップが読めない・少ない（${urls.length}本）`);
 const b=await chromium.launch();let k=0;
 async function work(){while(k<todo.length){const u=todo[k++];const pn=new URL(u).pathname.replace(/\/$/,'')||'/index';
  const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:1});const errs=[];p.on('pageerror',e=>errs.push(String(e.message).slice(0,80)));
  try{const r=await p.goto(u,{waitUntil:'domcontentloaded',timeout:40000});const st=r?r.status():0;if(st!==200)log.push(`× 本番（${name}）開けない ${st}：${pn}`);
   await p.waitForTimeout(3200);
   const m=await p.evaluate(()=>({t:document.title,x:document.body.innerText,over:document.documentElement.scrollWidth-innerWidth,
     broken:[...document.querySelectorAll('img')].filter(i=>i.offsetParent&&i.complete&&!i.naturalWidth).length,
     emp:[...document.querySelectorAll('main a[href],article a[href]')].filter(a=>{if(!a.offsetParent||(a.innerText||a.textContent||'').trim()||(a.textContent||'').trim()||a.querySelector('img,svg,picture')||a.getAttribute('aria-label')||a.title)return false;const r=a.getBoundingClientRect(),c=getComputedStyle(a);return r.width>20&&r.height>20&&c.visibility!=='hidden'&&+c.opacity>0.1&&c.backgroundImage==='none'&&c.position!=='absolute'}).length,
     h1:(document.querySelector('h1')||{}).innerText||''}));
   if(m.over>4)log.push(`× 本番（${name}）横にはみ出し ${m.over}px：${pn}`);
   if(m.broken)log.push(`× 本番（${name}）壊れた絵 ${m.broken}枚：${pn}`);
   if(m.x.replace(/\s/g,'').length<200)log.push(`× 本番（${name}）中身がほぼ空（${m.x.replace(/\s/g,'').length}字）：${pn}`);
   if(!m.h1.trim())log.push(`？ 変（${name}）見出し（h1）が無い：${pn}`);
   if(m.emp)log.push(`？ 変（${name}）字の無いリンク ${m.emp}本：${pn}`);
   if(errs.length)log.push(`？ 変（${name}）画面のエラー：${pn}「${errs[0]}」`);
   const f=path.join(out,name,pn.replace(/^\//,'')+'.html');fs.mkdirSync(path.dirname(f),{recursive:true});
   fs.writeFileSync(f,`<title>${esc(m.t)}</title>\n<h1>${esc(m.h1)}</h1>\n`+m.x.split('\n').filter(l=>l.trim()).map(l=>`<p>${esc(l)}</p>`).join('\n'));
  }catch(e){log.push(`× 本番（${name}）開けない：${pn} ${String(e.message).slice(0,50)}`)}
  await p.close()}}
 await Promise.all([work(),work(),work(),work()]);await b.close();
 fs.writeFileSync(path.join(out,name+'-log.txt'),log.join('\n')+'\n');console.log(log.slice(0,40).join('\n'))})();
