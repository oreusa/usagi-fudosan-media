// 12/6 HP の全ページを本当に押して確かめる（関西・関東 × スマホ・PC）。owner「全部押して、バグ・動き・押し間違え・他社より悪い所・PCも」。
// きっかけ：家と土地で「大阪市都島区」を押すと板が空（星の飾り .tw と同じ名前で中身が消えていた）。今までの点検は板を開いた後の中身を見ていなかった。
// node tools/livetest/tapall.js <出力フォルダ> <k|t> <sp|pc>
// 1ページごとに：エラー・壊れた読み込み・横ずれ・壊れた絵・速さ（開くまで・LCP・ずれ CLS・重い処理）・そろい（上の帯・下のバー・MENU・足）
//               隠れて押せない物・小さすぎ・近すぎ（スマホ）・ページ内のボタンを全部押す（空の板・押しても何も起きない・押した後のエラー）
const {chromium,devices}=require('playwright');const fs=require('fs');
const [out,R,V]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const base=process.env.TA_BASE||(R==='t'?'https://kanto.townnote.app':'https://kansai.townnote.app');
const SKIP=/^\/(o|machi|jikka|kaiten|townnotes|card|promo|kyu|stats|c|wx|api|shin|assets|okaimono-[a-z0-9]+)(\/|$)./;
const MAXP=+process.env.TA_MAX||150,MAXCLICK=V==='sp'?40:20;
(async()=>{const b=await chromium.launch();
 const ctxo=V==='sp'?{...devices['iPhone 13']}:{viewport:{width:1366,height:860},deviceScaleFactor:1};
 const ctx=await b.newContext(ctxo);
 // 12/6 数える窓口（/c・/wx・/stats・/api）は呼ばない＝Cloudflare の無料枠を食わない・来た人の数を汚さない
 await ctx.route(u=>{try{const x=new URL(u);return /townnote\.app$/.test(x.hostname)&&/^\/(c|wx|stats|api)(\/|$|\?)/.test(x.pathname)}catch(e){return false}},r=>r.abort());
 await ctx.addInitScript(()=>{try{localStorage.setItem('usagi_owner','1')}catch(e){}
  window.__cls=0;window.__lt=0;window.__lcp=0;
  try{new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__cls+=e.value}).observe({type:'layout-shift',buffered:true})}catch(e){}
  try{new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lt+=Math.max(0,e.duration-50)}).observe({type:'longtask',buffered:true})}catch(e){}
  try{new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true})}catch(e){}});
 const rep=[],seen=new Set(),q=[process.env.TA_START||'/'],samp={};let n=0;
 const visit=async(u)=>{const p=await ctx.newPage();const er=[],bad=[];
  p.on('pageerror',e=>er.push(String(e.message).slice(0,140)));
  p.on('response',x=>{const s=x.status();if(s>=400&&x.url().startsWith(base)&&!/\/(api|c|wx)\//.test(x.url()))bad.push(s+' '+x.url().replace(base,'').slice(0,90))});
  p.on('dialog',d=>d.dismiss().catch(()=>{}));
  const t0=Date.now();let st=0;
  /* 12/6 続けて開くと関東で 429（混みすぎ）が出た→少し間をあけ、429 は 8秒待って1回だけ開き直す */await new Promise(r=>setTimeout(r,250));for(let tr=0;tr<2;tr++){try{const x=await p.goto(base+u,{waitUntil:'load',timeout:45000});st=x?x.status():0}catch(e){er.push('goto '+String(e.message).slice(0,60))}if(st!==429)break;await new Promise(r=>setTimeout(r,8000));bad.length=0}
  const load=Date.now()-t0;await p.waitForTimeout(2000);
  let m={};try{m=await p.evaluate((sp)=>{const H=document.documentElement,vis=e=>{const r=e.getBoundingClientRect();const cs=getComputedStyle(e);return r.width>0&&r.height>0&&cs.visibility!=='hidden'&&cs.opacity!=='0'};
   const T=s=>(s||'').trim().replace(/\s+/g,' ');
   const fixedUp=e=>{for(;e&&e!==document.body;e=e.parentElement){const p=getComputedStyle(e).position;if(p==='fixed')return true}return false};/* 12/6 貼り付く(sticky)物は一番上では普通に流れる＝下のバーの後ろを通るだけ */
   // 押せる物：隠れて押せない・小さすぎ・近すぎ
   const tg=[...document.querySelectorAll('a[href],button,[role=button],input,select,summary,label[for]')].filter(e=>vis(e)&&!e.closest('[aria-hidden=true],.sh:not(.op),#mu:not(.op)'));
   const hid=[],small=[],near=[];const lab=e=>(T(e.getAttribute('aria-label')||e.textContent||e.value||e.getAttribute('href')||e.tagName)).slice(0,24);
   const vh=innerHeight;
   for(const e of tg){const r=e.getBoundingClientRect();if(r.bottom<0||r.top>vh)continue;const cx=r.left+r.width/2,cy=r.top+r.height/2;if(cx<0||cx>innerWidth)continue;
    const hit=document.elementFromPoint(cx,cy);if(hit&&hit!==e&&!e.contains(hit)&&!hit.contains(e)&&!(e.tagName==='LABEL')){if(!fixedUp(hit)||fixedUp(e))hid.push(lab(e)+' ← '+(hit.id?'#'+hit.id:'')+(hit.className&&hit.className.baseVal===undefined?'.'+String(hit.className).split(' ')[0]:''))}
    if(sp&&!(e.tagName==='A'&&getComputedStyle(e).display==='inline')&&(r.width<32||r.height<32)&&!e.closest('p,li>small,.cr,.ft,footer'))small.push(lab(e)+' '+Math.round(r.width)+'x'+Math.round(r.height))}
   if(sp){const rs=tg.map(e=>[e,e.getBoundingClientRect()]).filter(x=>x[1].top<vh&&x[1].bottom>0);
    for(let i=0;i<rs.length;i++)for(let j=i+1;j<rs.length;j++){const a=rs[i][1],c=rs[j][1];if(rs[i][0].contains(rs[j][0])||rs[j][0].contains(rs[i][0]))continue;
     if(fixedUp(rs[i][0])!==fixedUp(rs[j][0]))continue;const ov=!(a.right<=c.left+1||c.right<=a.left+1||a.bottom<=c.top+1||c.bottom<=a.top+1);if(ov&&rs[i][0].getAttribute('href')!==rs[j][0].getAttribute('href'))near.push(lab(rs[i][0])+' ⇄ '+lab(rs[j][0]))}}
   const nav=performance.getEntriesByType('navigation')[0]||{};
   return {title:document.title.slice(0,60),txt:document.body.innerText.length,over:Math.max(H.scrollWidth-innerWidth,sp?innerWidth-screen.width:0)/* 12/6 長いURLでスマホの画面ごと広がると scrollWidth では見えない */,
    broken:[...document.querySelectorAll('img')].filter(i=>vis(i)&&i.complete&&!i.naturalWidth).map(i=>(i.currentSrc||i.src).slice(-60)).slice(0,5),
    imgs:[...document.querySelectorAll('img')].filter(vis).length,
    parts:{top:!!document.querySelector('#tb,.tb,header'),bar:!!document.querySelector('#nav,#bar,.tnbar,#v2bar,.bb,nav.nb'),menu:!!document.querySelector('#mu,.mn,[aria-label*=MENU],[aria-label*=メニュー]'),foot:!!document.querySelector('.ft,footer'),h1:document.querySelectorAll('h1').length,
     shin:!!document.querySelector('link[href*="/shin/shin.css"]'),look:((document.querySelector('link[href*="look.css"]')||{}).href||'').replace(/.*\?/,''),nx:((document.querySelector('#nxcss')||{}).href||'').replace(/.*\?/,'')},
    hid:[...new Set(hid)].slice(0,8),small:[...new Set(small)].slice(0,8),near:[...new Set(near)].slice(0,8),
    perf:{dcl:Math.round(nav.domContentLoadedEventEnd||0),lcp:Math.round(window.__lcp),cls:+window.__cls.toFixed(3),long:Math.round(window.__lt),kb:Math.round(performance.getEntriesByType('resource').reduce((s,x)=>s+(x.transferSize||0),0)/1024)},
    links:[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))}},V==='sp')}catch(e){er.push('eval '+String(e.message).slice(0,60))}
  // ページの中のボタンを全部押す（よそへ飛ぶ a は押さない・同じ形は1回）
  const clicks=[];
  const TAG=()=>p.evaluate(()=>{const vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden'};
    let k=0;const o=[],seen=new Set();
    for(const e of document.querySelectorAll('button,[role=button],summary,a[href^="#"],a[href=""],[data-id],[onclick]')){
     if(!vis(e)||e.closest('.sh,#mu,[aria-hidden=true]'))continue;/* 本物の送信はしない約束（申し込み・声） */if(e.closest('form')&&(e.type==='submit'||e.matches('input[type=submit]')))continue;if(e.matches('a[href]:not([href^="#"]):not([href=""])'))continue;
     const s=(e.className&&String(e.className).split(' ')[0]||'')+'|'+(e.parentElement&&e.parentElement.id||e.parentElement&&String(e.parentElement.className).split(' ')[0]||'')+'|'+e.tagName;
     const t=(e.getAttribute('aria-label')||e.textContent||'').trim().replace(/\s+/g,' ').slice(0,20);
     const key=s+(e.closest('#rk,.rk,ol,ul')?'':t);if(seen.has(key))continue;seen.add(key);k++;e.setAttribute('data-ta',key);o.push([key,t])}return o});
  try{const sigs=await TAG();if(process.env.TA_ALL)console.log(JSON.stringify(sigs));
   for(const [k,t] of sigs.slice(0,MAXCLICK)){const ec=er.length;const url0=p.url();
    const before=await p.evaluate(()=>{window.__fx=new Set([...document.querySelectorAll('body *')].filter(e=>getComputedStyle(e).position==='fixed'&&e.getBoundingClientRect().width*e.getBoundingClientRect().height>=innerWidth*innerHeight*.5&&getComputedStyle(e).display!=='none'&&getComputedStyle(e).visibility!=='hidden'));window.__mut=0;if(!window.__mo){window.__mo=new MutationObserver(l=>{window.__mut+=l.length});window.__mo.observe(document.body,{subtree:true,childList:true,attributes:true,characterData:true})}return scrollY});
    let ok=true,why='';await TAG().catch(()=>{});const L=p.locator('[data-ta]').filter({has:p.locator(':scope')}).and(p.locator(`[data-ta=${JSON.stringify(k)}]`)).first();const live=await L.evaluate(e=>{const cs=getComputedStyle(e);let o=1;for(let x=e;x;x=x.parentElement)o*=+getComputedStyle(x).opacity;return o>.1&&cs.pointerEvents!=='none'&&e.getBoundingClientRect().width>0},null,{timeout:1500}).catch(()=>false);if(!live)continue;
    try{await L.scrollIntoViewIfNeeded({timeout:2000});await L.click({timeout:3000})}catch(e){ok=false;const em=String(e.message);const hm=em.match(/<([a-z]+)[^>]*?(?:id="([^"]+)")?[^>]*?(?:class="([^"]+)")?[^>]*>[^\n]*intercepts pointer events/);why=hm?'かぶっている '+hm[1]+(hm[2]?'#'+hm[2]:'')+(hm[3]?'.'+hm[3].split(' ')[0]:''):(em.match(/not visible|outside of the viewport|detached|Timeout/)||['?'])[0]}
    await p.waitForTimeout(800);
    let res={};const pn=x=>{try{return new URL(x).pathname.replace(/\.html$/,'')}catch(e){return x}};if(pn(p.url())!==pn(url0)){res={nav:p.url().replace(base,'')}}
    else res=await p.evaluate(async(y0)=>{/* 写真から開く板は移りの途中なので、落ち着くまで待つ */if(document.querySelector('#sh.op.nov,html.vtt'))await new Promise(r=>setTimeout(r,900));const sh=document.querySelector('#sh.op');let sheet=null;
      if(sh){const c=document.querySelector('#shc');const r=c?c.getBoundingClientRect():{height:0};const f=c&&c.firstElementChild;
       sheet={h:Math.round(r.height),first:f?getComputedStyle(f).display+'/'+Math.round(f.getBoundingClientRect().height):'none',txt:c?c.innerText.trim().length:0}}
      // 開いた覆い（固定で画面の半分以上）で中身の字が少ない＝空の板
      let empty=null;for(const e of document.querySelectorAll('body *')){const cs=getComputedStyle(e);if(window.__fx.has(e)||cs.pointerEvents==='none'||cs.position!=='fixed'||cs.visibility==='hidden'||cs.display==='none')continue;const r=e.getBoundingClientRect();if(r.width*r.height<innerWidth*innerHeight*.5)continue;if(+cs.opacity<.1)continue;const t=e.innerText.trim().length;if(t<15&&!e.querySelector('img,canvas,svg,iframe,video')){empty=(e.id?'#'+e.id:'.'+String(e.className).split(' ')[0])}}
      // 12/6 開いた覆いの「閉じる」が他の物（上の題の帯など）に隠れて押せない
      let noclose=null;for(const e of document.querySelectorAll('body *')){const cs=getComputedStyle(e);if(window.__fx.has(e)||cs.position!=='fixed'||cs.display==='none'||cs.visibility==='hidden'||+cs.opacity<.1)continue;const r=e.getBoundingClientRect();if(r.width*r.height<innerWidth*innerHeight*.5)continue;const x=e.querySelector('[aria-label="閉じる"],.x,.close');if(!x)continue;const q=x.getBoundingClientRect();if(!q.width)continue;/* 下へ動かした時だけ出る帯（上の題の帯など）も出した形で確かめる */const fx=[...document.querySelectorAll('body *')].filter(z=>z!==e&&!e.contains(z)&&!z.contains(e)&&getComputedStyle(z).position==='fixed'&&getComputedStyle(z).display!=='none');const sv=fx.map(z=>z.getAttribute('style'));fx.forEach(z=>z.style.cssText+=';opacity:1!important;visibility:visible!important;transform:none!important;pointer-events:auto!important');const h=document.elementFromPoint(q.left+q.width/2,q.top+q.height/2);fx.forEach((z,i)=>{if(sv[i]==null)z.removeAttribute('style');else z.setAttribute('style',sv[i])});if(h&&h!==x&&!x.contains(h)&&!(h.closest&&h.closest('.bk')&&e.contains(h)&&e.classList.contains('nov')))noclose=(e.id?'#'+e.id:'.'+String(e.className).split(' ')[0])+' ← '+(h.id?'#'+h.id:h.tagName.toLowerCase()+'.'+String(h.className).split(' ')[0])}
      return {mut:window.__mut,dy:Math.round(scrollY-y0),sheet,empty,noclose}},before);
    const bad=[];if(!ok)bad.push('押せない（'+why+'）');if(er.length>ec)bad.push('エラー '+er.slice(ec).join(' / ').slice(0,100));
    if(res.sheet&&(res.sheet.h<120||res.sheet.txt<20||/^none/.test(res.sheet.first)))bad.push('空の板 '+JSON.stringify(res.sheet));
    if(res.empty)bad.push('空の覆い '+res.empty);if(res.noclose)bad.push('閉じるが押せない '+res.noclose);
    if(ok&&!res.nav&&!res.sheet&&!res.mut&&!res.dy)bad.push('押しても何も起きない');
    clicks.push({t,bad,nav:res.nav||'',sheet:!!res.sheet});
    if(bad.length&&clicks.filter(c=>c.bad.length).length<=3){try{await p.screenshot({path:`${out}/${R}${V}_${(u.replace(/[^a-z0-9]+/gi,'_')||'top').slice(0,40)}_${clicks.length}.jpg`,type:'jpeg',quality:45})}catch(e){}}
    // 元へ戻す
    if(res.nav){try{await p.goBack({waitUntil:'load',timeout:15000});await p.waitForTimeout(700)}catch(e){}}
    else{await p.evaluate(()=>{try{if(window.SHIN&&SHIN.closeSheet)SHIN.closeSheet()}catch(e){}const m=document.querySelector('#mu.op .x,#mu.op [aria-label="閉じる"]');if(m)m.click();for(const e of document.querySelectorAll('body *')){const cs=getComputedStyle(e);if(window.__fx&&window.__fx.has(e)||cs.position!=='fixed'||cs.display==='none'||cs.visibility==='hidden')continue;const r=e.getBoundingClientRect();if(r.width*r.height<innerWidth*innerHeight*.5)continue;const x=e.querySelector('[aria-label="閉じる"]');if(x)x.click()}}).catch(()=>{});await p.keyboard.press('Escape').catch(()=>{});await p.waitForTimeout(300)}}
  }catch(e){er.push('click '+String(e.message).slice(0,80))}
  const links=m.links||[];delete m.links;
  const row=Object.assign({r:R,v:V,u,st,load,er:[...new Set(er)].slice(0,6),bad:[...new Set(bad)].slice(0,6)},m,{clicks:process.env.TA_ALL?clicks:clicks.filter(c=>c.bad.length),nclick:clicks.length});
  rep.push(row);console.log(R,V,u,st,load+'ms','err',row.er.length,'bad',row.bad.length,'click✕',row.clicks.length+'/'+clicks.length);
  await p.close();return links};
 // 他社くらべ（R=c）：競合の表から分野ごとに8件、同じ物差し（開く・LCP・ずれ・重い処理）だけ測る
 if(R==='c'){const L=fs.readFileSync('tools/kyougou/list.tsv','utf8').split('\n').filter(x=>x&&!x.startsWith('#')).map(x=>x.split('\t'));const by={};
  for(const [f,,nm,u] of L){by[f]=by[f]||[];if(by[f].length<8&&/^https:/.test(u||''))by[f].push([nm,u])}
  for(const f in by)for(const [nm,u] of by[f]){const p=await ctx.newPage();const t0=Date.now();let st=0;try{const x=await p.goto(u,{waitUntil:'load',timeout:30000});st=x?x.status():0}catch(e){}
   const load=Date.now()-t0;await p.waitForTimeout(2500);const pf=await p.evaluate(()=>({lcp:Math.round(window.__lcp),cls:+window.__cls.toFixed(3),long:Math.round(window.__lt)})).catch(()=>({}));
   rep.push({r:'c',v:V,f,nm,u,st,load,perf:pf});console.log(f,nm,st,load,JSON.stringify(pf));await p.close()}
  fs.writeFileSync(`${out}/c-${V}.json`,JSON.stringify(rep,null,1));await b.close();return}
 while(q.length&&n<MAXP){const u=q.shift();if(seen.has(u))continue;seen.add(u);n++;
  const links=await visit(u);
  for(const h of links){if(!h||/^(https?:|mailto:|tel:|#|javascript|data:)/.test(h))continue;let x=h.split('#')[0].split('?')[0].replace(/\.html$/,'');if(!x.startsWith('/'))continue;if(x.length>1)x=x.replace(/\/$/,'');
   if(/\.(json|xml|png|jpg|webp|txt|svg|pdf|js|css)$/.test(x))continue;
   const m2=x.match(SKIP);if(m2){const k=m2[1].replace(/-.*/,'');samp[k]=samp[k]||[];if(samp[k].length<3&&!samp[k].includes(x))samp[k].push(x);continue}
   if(/^\/kaitai-[a-z]+$/.test(x)&&!/ranking/.test(x)){samp.kaitai=samp.kaitai||[];if(samp.kaitai.length<3&&!samp.kaitai.includes(x))samp.kaitai.push(x);continue}
   if(!seen.has(x))q.push(x)}}
 if(!process.env.TA_NOSAMP)for(const k in samp)for(const x of samp[k])if(!seen.has(x)){seen.add(x);await visit(x)}
 fs.writeFileSync(`${out}/${R}-${V}.json`,JSON.stringify(rep,null,1));await b.close()})();
