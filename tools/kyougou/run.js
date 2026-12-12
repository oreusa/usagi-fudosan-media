// 12/4 owner「全部、2000くらい競合みて勝ってこい」「足りないならやれよ・月が本気で運用していく仕組みに」
// 競合の表（tools/kyougou/list.tsv・夜の【夜 競合】で毎日増える）から、いちばん長く見ていない N 件をスマホの幅で開いて数を取る。
// 同じ回に自分のページ（関西・関東の表紙・おでかけ・家と土地・おかいもの・開店閉店）も同じ物差しで測り、
// 分野ごとに「競合の真ん中・上位1/4」と比べて負けている物を stats/kyougou.md に出す（月の朝の回が上から直す）。
// node tools/kyougou/run.js <N>
const {chromium,devices}=require('playwright');const fs=require('fs');
const N=+process.argv[2]||150, ST='stats/kyougou.json', OUT='shots/kyougou/latest';
const OWN=[['表紙','関西','https://kansai.townnote.app/'],['表紙','関東','https://kanto.townnote.app/'],
 ['おでかけ','関西','https://kansai.townnote.app/odekake'],['おでかけ','関東','https://kanto.townnote.app/odekake'],
 ['家と土地','関西','https://kansai.townnote.app/fudosan-list'],['家と土地','関東','https://kanto.townnote.app/fudosan-list'],
 ['おかいもの','関西','https://kansai.townnote.app/okaimono'],['おかいもの','関東','https://kanto.townnote.app/okaimono'],
 ['開店閉店','関西','https://kansai.townnote.app/kaiten'],['開店閉店','関東','https://kanto.townnote.app/kaiten']];
const L=fs.readFileSync('tools/kyougou/list.tsv','utf8').split('\n').filter(l=>l&&!l.startsWith('#')).map(l=>l.split('\t')).filter(r=>/^https?:\/\//.test(r[3]||''));
const S=fs.existsSync(ST)?JSON.parse(fs.readFileSync(ST,'utf8')):{site:{},own:{}};
const pick=L.map(r=>({bu:r[0],rg:r[1],nm:r[2],u:r[3]})).sort((a,b)=>((S.site[a.u]||{}).at||'').localeCompare((S.site[b.u]||{}).at||'')).slice(0,N);
function race(p,ms){return Promise.race([p,new Promise((_,j)=>setTimeout(()=>j(new Error('timeout')),ms))])}
async function measure(b,u,shot){const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1,locale:'ja-JP'});const p=await c.newPage();
 try{return await race((async()=>{const t0=Date.now();await p.goto(u,{waitUntil:'domcontentloaded',timeout:25000});const dcl=Date.now()-t0;await p.waitForTimeout(3000);
  await p.evaluate(async()=>{for(let y=0;y<2600;y+=650){scrollTo(0,y);await new Promise(r=>setTimeout(r,150))}scrollTo(0,0)});await p.waitForTimeout(500);
  const m=await p.evaluate(()=>{const H=innerHeight,W=innerWidth;const vis=e=>{const r=e.getBoundingClientRect();return r.width>=56&&r.height>=40?r:null};
   // 12/4 背景の写真（CSS の background-image: url()）も写真として数える（表紙の扉など。<img> だけだと少なく出た）
   const bg=[...document.querySelectorAll('body *')].filter(e=>{const b=getComputedStyle(e).backgroundImage;return b&&b.indexOf('url(')>=0&&!/\.svg|data:image\/svg/.test(b)&&vis(e)}).map(e=>e.getBoundingClientRect());
   const im=[...document.images].filter(i=>i.naturalWidth>0&&!/\.svg(\?|$)/.test(i.currentSrc||i.src)&&vis(i)).map(i=>i.getBoundingClientRect()).concat(bg);
   /* 12/13 夜（Astra）の指摘：横にはみ出したスライドも数え、重なりも二重に数えていた → 画面の中に見えている所だけを、重なりなしで（格子 30×60 で数える） */const iv=im.filter(r=>r.top<H&&r.bottom>0&&r.left<W&&r.right>0);let hit=0;for(let gx=0;gx<30;gx++)for(let gy=0;gy<60;gy++){const x=(gx+.5)*W/30,y=(gy+.5)*H/60;if(iv.some(r=>x>=r.left&&x<r.right&&y>=r.top&&y<r.bottom))hit++}const area1=hit/1800;const _a1=Math.min(1,area1);
   const txt=(document.body.innerText||'').replace(/\s+/g,'');
   const cards=[...document.querySelectorAll('a,button')].filter(a=>{const r=a.getBoundingClientRect();return r.top<H*3&&r.height>=60&&(a.querySelector('img')||[...a.querySelectorAll('*')].some(e=>getComputedStyle(e).backgroundImage.indexOf('url(')>=0))}).length;
   return {img3:im.filter(r=>r.top<H*3&&r.left<W&&r.right>0).length,area1:+_a1.toFixed(3),cards3:cards,chars:txt.length,h:document.body.scrollHeight,
     search:!!document.querySelector('input[type=search],input[name*=q],input[placeholder*="探"],input[placeholder*="検索"]'),
     map:!!document.querySelector('.leaflet-container,.mapboxgl-map,.gm-style,svg[aria-label*="地図"]'),title:document.title.slice(0,80)}});
  if(shot){await p.screenshot({path:shot,type:'jpeg',quality:50,clip:{x:0,y:0,width:390,height:844}})}
  return {...m,dcl}})(),45000)}catch(e){return {err:String(e.message||e).slice(0,100)}}finally{await c.close().catch(()=>{})}}
(async()=>{fs.mkdirSync(OUT,{recursive:true});const b=await chromium.launch();const at=new Date().toISOString().slice(0,16);
 for(const [bu,rg,u] of OWN){const m=await measure(b,u,`${OUT}/_own_${bu}_${rg}.jpg`);S.own[bu+'|'+rg]={u,at,...m}}
 // 12/4 2000件に向けて4つ同時に開く（1件ずつだと150件で20分以上）
 let i=0;const W=async()=>{while(i<pick.length){const k=++i,x=pick[k-1],sp=`${OUT}/${String(k).padStart(3,'0')}.jpg`;const m=await measure(b,x.u,sp);S.site[x.u]={bu:x.bu,rg:x.rg,nm:x.nm,at,shot:sp,...m}}};
 await Promise.all([W(),W(),W(),W()]);
 await b.close();fs.writeFileSync(ST,JSON.stringify(S));
 // くらべ：分野ごとに 競合の真ん中・上位1/4 と自分
 const K=[['img3','3画面までの写真の数',1],['area1','1画面目の写真の広さ',1],['cards3','3画面までの写真つきの入口',1],['dcl','開くまでの時間(ms)',-1]];
 const q=(a,f)=>{a=a.slice().sort((x,y)=>x-y);return a.length?a[Math.min(a.length-1,Math.floor((a.length-1)*f))]:null};
 const bus=[...new Set(Object.values(S.site).map(s=>s.bu))];const md=['# 競合くらべ（'+at.replace('T',' ')+' UTC・tools/kyougou/run.js）','',
  `競合の表 ${L.length}件・測れた ${Object.values(S.site).filter(s=>!s.err).length}件（目標 2000）。✕＝競合の真ん中に負け、△＝上位1/4に届かない。月の朝の回は ✕ を上から直す。`,''];
 for(const bu of bus){const C=Object.values(S.site).filter(s=>s.bu===bu&&!s.err);if(!C.length)continue;md.push(`## ${bu}（競合 ${C.length}件）`,'');
  md.push('| 物差し | 競合の真ん中 | 上位1/4 | 関西 | 関東 |','|---|---|---|---|---|');
  for(const [k,lab,dir] of K){const v=C.map(s=>s[k]).filter(x=>x!=null),m=q(v,.5),t=q(v,dir>0?.75:.25);
   const cell=rg=>{const o=S.own[bu+'|'+rg];if(!o||o.err||o[k]==null)return '—';const x=o[k];const lose=dir>0?x<m:x>m,weak=dir>0?x<t:x>t;return (lose?'✕ ':weak?'△ ':'○ ')+x};
   md.push(`| ${lab} | ${m} | ${t} | ${cell('関西')} | ${cell('関東')} |`)}
  const top=C.filter(s=>s.area1!=null).sort((a,b)=>(b.area1+b.cards3/20)-(a.area1+a.cards3/20)).slice(0,5);
  md.push('','見た目の強い競合（写真の広さ＋入口の数）：'+top.map(s=>`${s.nm}（${s.shot}）`).join('、'),'')}
 const er=Object.values(S.site).filter(s=>s.err).length;md.push(`開けなかった競合：${er}件（3回続いたら表から外す候補）`);
 fs.writeFileSync('stats/kyougou.md',md.join('\n')+'\n');console.log('done',pick.length,'list',L.length)})();
