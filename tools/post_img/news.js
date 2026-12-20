// 投稿の表紙の絵・12/20〜「TOWN NOTE NEWS」の形。
// 12/20 owner「画像もっと工夫しろよ。どれもお洒落にもニュース感もなくておもんない」→ 字だけの空・切符・ポップの形をやめ、ニュースの形にした。
//   全部の形に共通：上に黒い題字（TOWN NOTE NEWS・日付・曜日）・赤や紺の札（NEW OPEN／EVENT／DATA）・太い見出し・事実の帯（日付・場所・時間）・出典の行（公式の発表・M/D時点）。
//   中身で絵を選ぶ：
//     map    … 開店・閉店。店の住所の地図（国土地理院の淡色地図）にピン。「どこに開くか」がひと目で分かる。
//     photo  … 催し。写真を大きく（cr 必須）。
//     mosaic … まとめ1枚。催しの写真を6枚並べ、か所数を大きく。
//     data   … 路線ランキング・家と土地・ひと駅。大きい数字と棒グラフ。
// spec＝[{name, nw:'map'|'photo'|'mosaic'|'data', tag, tagjp, head, big, wd, unit, place, time, cap, src, ll:[lat,lng], photo:{im,cr,pos}, photos:[{im,cr}], rows:[[名前,数,強調]], note}]
//   ll は tools/post_img/geo.py が pl（住所）から国土地理院の住所検索で入れる。地図の下に「地図：国土地理院」を必ず出す。
// 出来上がりは card.js と同じ（OUT_DIR か media/post に card-<name>.jpg・cards.json）。はみ出す時は字を小さくし、それでも入らなければ作らない（×）。
// 関東 akari scripts/post_news.js は写し（片方を直したら必ずもう片方へ）。
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const CFG=require(process.env.CARD_CFG||'./card-config.js');
const R=CFG.root||path.join(__dirname,'..','..');
const OUT=process.env.OUT_DIR||CFG.out;
const REG=CFG.region||'関西',AREA=CFG.area||'KANSAI';
const esc=s=>String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const head=s=>esc(s).split('&lt;br&gt;').map(l=>`<span class="ln">${l.replace(/&lt;em&gt;/g,'<em>').replace(/&lt;\/em&gt;/g,'</em>')}</span>`).join('');
const b64=f=>{f=path.isAbsolute(f)?f:path.join(R,f);const e=path.extname(f).slice(1).toLowerCase().replace('jpg','jpeg');return `data:image/${e};base64,`+fs.readFileSync(f).toString('base64')};
const font=f=>`data:font/ttf;base64,`+fs.readFileSync(path.join(CFG.fonts||path.join(R,'links','assets'),f)).toString('base64');
const FONTS=`@font-face{font-family:ZK;font-weight:700;src:url(${font('ZenKakuGothicNew-Bold.ttf')})}
@font-face{font-family:ZK;font-weight:500;src:url(${font('ZenKakuGothicNew-Medium.ttf')})}
@font-face{font-family:Jost;font-weight:100 900;src:url(${font('Jost-VF.ttf')})}`;
const WD=['SUN','MON','TUE','WED','THU','FRI','SAT'],WJ=['日','月','火','水','木','金','土'];
const jst=()=>new Date(Date.now()+9*3600e3);
// 札の色：開店＝赤・閉店＝墨・催し＝紺と金・数字＝青・家＝緑青
const TAG={open:['#E1251B','#fff'],close:['#2B2B2B','#fff'],event:['#14213D','#F2C14E'],data:['#1E56C8','#fff'],ie:['#0E6E6A','#fff']};
function day(x){const t=jst();let y=t.getUTCFullYear(),mo=t.getUTCMonth()+1,d=t.getUTCDate();const m=(x.name||'').match(/-(\d{2})(\d{2})-/);
  if(m){mo=+m[1];d=+m[2];if(mo<t.getUTCMonth()+1-6)y++}const w=new Date(Date.UTC(y,mo-1,d)).getUTCDay();return {y,mo,d,w}}
// 地図：緯度経度→国土地理院のタイル（z=16）。ピンの位置が絵の中心より少し上に来るように並べる
// タイルは 128px で並べる（絵は2倍で撮るので、256px のタイルがそのままの細かさで出る・字も小さくなる）
function tiles(ll,W,H,z,cy){const T=128,n=2**z,lat=ll[0]*Math.PI/180;const px=(ll[1]+180)/360*n*T,py=(1-Math.log(Math.tan(lat)+1/Math.cos(lat))/Math.PI)/2*n*T;
  const ox=px-W/2,oy=py-H*cy;const out=[];for(let tx=Math.floor(ox/T);tx<=Math.floor((ox+W)/T);tx++)for(let ty=Math.floor(oy/T);ty<=Math.floor((oy+H)/T);ty++)
  out.push(`<img src="https://cyberjapandata.gsi.go.jp/xyz/pale/${z}/${tx}/${ty}.png" style="left:${tx*T-ox}px;top:${ty*T-oy}px">`);return out.join('')}
const CSS=(c)=>`${FONTS}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:540px;height:675px;overflow:hidden}
body{font-family:ZK,sans-serif;color:#111;background:#F6F3EE;-webkit-font-smoothing:antialiased;position:relative}
.w{position:absolute;inset:0;display:flex;flex-direction:column}
.mast{height:46px;flex:none;background:#0F0F10;color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 20px}
.mast .lg{display:flex;align-items:center;gap:8px;font:600 13px Jost;letter-spacing:.3em}
.mast .lg i{width:22px;height:22px;border-radius:50%;background:url(${c.logo}) center/cover;flex:none}
.mast .lg b{color:${c.tag[0]==='#14213D'?'#F2C14E':c.tag[0]==='#2B2B2B'?'#bbb':c.tag[0]};font-weight:700}
.mast .dt{font:500 12px Jost;letter-spacing:.14em;opacity:.85}
.tag{display:inline-flex;align-items:stretch;font-weight:700;box-shadow:0 4px 14px rgba(0,0,0,.18)}
.tag .a{background:${c.tag[0]};color:${c.tag[1]};font:700 13px Jost;letter-spacing:.22em;padding:7px 12px}
.tag .b{background:#fff;color:#111;font:700 13px ZK;padding:7px 11px;letter-spacing:.06em}
h1{font-weight:700;line-height:1.18;letter-spacing:.01em}
h1 .ln{display:block;white-space:nowrap}
h1 em{font-style:normal;background:linear-gradient(transparent 58%,${c.mark} 58%,${c.mark} 92%,transparent 92%);padding:0 2px}
.facts{display:flex;border-top:2px solid #111;border-bottom:1px solid #111}
.facts>div{flex:1;padding:9px 12px 10px;border-left:1px solid #CFC9BF;min-width:0}
.facts>div:first-child{border-left:0;padding-left:0}
.facts small{display:block;font:500 10.5px ZK;color:#6B655C;letter-spacing:.12em}
.facts b{display:block;font:700 17px ZK;white-space:nowrap;margin-top:3px}
.facts b.n{font:600 30px Jost;letter-spacing:-.01em;line-height:1}
.facts b.n s{text-decoration:none;font:700 14px ZK;margin-left:4px}
.foot{display:flex;justify-content:space-between;align-items:flex-end;gap:10px;font:500 10.5px ZK;color:#5C574F}
.foot .go{font:700 11.5px ZK;color:#111;white-space:nowrap}
.foot .go u{text-decoration:none;color:${c.tag[0]==='#14213D'?'#14213D':c.tag[0]}}
.cr{position:absolute;font:500 8.5px ZK;color:#fff;opacity:.85;text-shadow:0 1px 2px rgba(0,0,0,.6)}
`;
function shell(x,c,inner){const D=day(x);
  return `<!doctype html><html><head><meta charset="utf-8"><style>${CSS(c)}${c.css||''}</style></head><body><div class="w">
<div class="mast"><span class="lg"><i></i>TOWN NOTE <b>NEWS</b></span><span class="dt">${D.y}.${String(D.mo).padStart(2,'0')}.${String(D.d).padStart(2,'0')} ${WD[D.w]} — ${esc(AREA)}</span></div>
${inner}</div></body></html>`}
const tagH=(x,c)=>`<span class="tag"><span class="a">${esc(x.tag||'NEWS')}</span>${x.tagjp?`<span class="b">${esc(x.tagjp)}</span>`:''}</span>`;
const factsH=x=>{const f=[];if(x.big)f.push(`<div><small>${esc(x.bigk||'オープン')}</small><b class="n">${esc(x.big)}<s>${esc(x.wd||'')}</s></b></div>`);
  if(x.place)f.push(`<div><small>場所</small><b>${esc(x.place)}</b></div>`);if(x.time)f.push(`<div><small>${esc(x.timek||'時間')}</small><b>${esc(x.time)}</b></div>`);
  return f.length?`<div class="facts">${f.join('')}</div>`:''};
const footH=x=>`<div class="foot"><span>${esc(x.src||'')}</span><span class="go">${esc(REG)}の${esc(x.go||'開店閉店')}は <u>TOWN NOTE</u> で →</span></div>`;

function HTML(x,hs){const kind=x.kind||(x.nw==='map'?(/CLOSE|閉/.test(x.tag||'')?'close':'open'):x.nw==='data'?(x.ie?'ie':'data'):'event');
  const c={tag:TAG[kind],mark:kind==='event'?'#F2C14E':kind==='data'||kind==='ie'?'#BFD3FF':'#FFD84D',logo:b64(CFG.logoDay||CFG.logo)};
  if(x.nw==='map'){const W=540,H=372;
    c.css=`.map{position:relative;height:${H}px;flex:none;overflow:hidden;background:#E9E5DD}
.map img{position:absolute;width:128px;height:128px;filter:grayscale(1) sepia(.15);opacity:.5}
.map:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(246,243,238,0) 62%,#F6F3EE 100%)}
.map .t{position:absolute;left:20px;top:18px;z-index:3}
.pin{position:absolute;left:${W/2}px;top:${Math.round(H*.5)}px;z-index:2}
.pin .r{position:absolute;left:-46px;top:-46px;width:92px;height:92px;border-radius:50%;background:${c.tag[0]}22;border:2px solid ${c.tag[0]}66}
.pin .d{position:absolute;left:-13px;top:-13px;width:26px;height:26px;border-radius:50%;background:${c.tag[0]};border:4px solid #fff;box-shadow:0 3px 10px rgba(0,0,0,.35)}
.pin .l{position:absolute;left:22px;top:-46px;background:#111;color:#fff;font:700 13px ZK;padding:6px 10px;white-space:nowrap;border-radius:3px}
.pin .l:after{content:"";position:absolute;left:-6px;bottom:8px;border:6px solid transparent;border-right-color:#111;border-left:0}
.map .cr{right:12px;bottom:8px;color:#5C574F;text-shadow:none;z-index:3}
.bd{flex:1;display:flex;flex-direction:column;padding:6px 22px 18px;gap:14px}
.bd .br{font:700 17px ZK;color:#5C574F;letter-spacing:.04em}
.bd h1{font-size:${hs}px;margin-top:-8px}
.bd .sp{flex:1}`;
    const brand=x.brand?`<div class="br">${esc(x.brand)}</div>`:'';
    return {html:shell(x,c,`<div class="map">${tiles(x.ll,W,H,x.z||16,.5)}<div class="t">${tagH(x,c)}</div>
<div class="pin"><span class="r"></span><span class="d"></span><span class="l">${esc(x.pin||'ここ')}</span></div><span class="cr">地図：国土地理院</span></div>
<div class="bd">${brand}<h1>${head(x.head)}</h1><div class="sp"></div>${factsH(x)}${x.cap?`<div style="font:500 13px ZK;color:#2C2925;line-height:1.5">${esc(x.cap)}</div>`:''}${footH(x)}</div>`)}}
  if(x.nw==='photo'){const P=x.photo;
    c.css=`.ph{position:relative;height:372px;flex:none;overflow:hidden}
.ph img{width:100%;height:100%;object-fit:cover}
.ph:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.25),rgba(0,0,0,0) 30%,rgba(0,0,0,0) 70%,rgba(0,0,0,.35))}
.ph .t{position:absolute;left:20px;top:18px;z-index:2}.ph .cr{right:12px;bottom:8px;z-index:2}
.bd{flex:1;display:flex;flex-direction:column;padding:18px 22px 18px;gap:12px}
.bd h1{font-size:${hs}px}.bd .sp{flex:1}`;
    return {html:shell(x,c,`<div class="ph"><img src="${b64(P.im)}" style="object-position:${esc(P.pos||'50% 50%')}"><div class="t">${tagH(x,c)}</div><span class="cr">写真：${esc(P.cr)}</span></div>
<div class="bd"><h1>${head(x.head)}</h1><div class="sp"></div>${factsH(x)}${footH(x)}</div>`)}}
  if(x.nw==='mosaic'){const ps=(x.photos||[]).slice(0,6);
    c.css=`.mo{position:relative;height:330px;flex:none;display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:1fr 1fr;gap:3px;background:#0F0F10}
.mo div{position:relative;overflow:hidden}.mo img{width:100%;height:100%;object-fit:cover;filter:saturate(1.1)}
.mo div span{position:absolute;left:6px;bottom:5px;font:700 10.5px ZK;color:#fff;text-shadow:0 1px 3px rgba(0,0,0,.8);white-space:nowrap}
.mo .t{position:absolute;left:20px;top:18px;z-index:2}
.cnt{position:absolute;right:16px;bottom:-34px;z-index:3;background:${c.tag[0]};color:${c.tag[1]};width:128px;height:128px;border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 8px 24px rgba(0,0,0,.3);border:4px solid #F6F3EE}
.cnt b{font:600 52px Jost;line-height:.9}.cnt s{text-decoration:none;font:700 14px ZK;color:#fff}
.bd{flex:1;display:flex;flex-direction:column;padding:16px 22px 16px;gap:11px}
.bd h1{font-size:${hs}px;padding-right:120px}.bd .sp{flex:1}
.ls{display:grid;grid-template-columns:1fr 1fr;gap:4px 16px;font:500 13px ZK}.ls div{display:flex;justify-content:space-between;border-bottom:1px dotted #B9B2A6;padding:3px 0}.ls b{font:600 15px Jost}
.crs{font:500 8px ZK;color:#7A746B;line-height:1.4}`;
    return {html:shell(x,c,`<div class="mo">${ps.map(p=>`<div><img src="${b64(p.im)}"><span>${esc(p.n||'')}</span></div>`).join('')}<div class="t">${tagH(x,c)}</div><div class="cnt"><b>${esc(x.count)}</b><s>${esc(x.countu||'か所')}</s></div></div>
<div class="bd"><h1>${head(x.head)}</h1>${x.rows?`<div class="ls">${x.rows.map(r=>`<div><span>${esc(r[0])}</span><b>${esc(r[1])}</b></div>`).join('')}</div>`:''}<div class="sp"></div>
${x.note?`<div style="font:700 13.5px ZK;color:${c.tag[0]}">${esc(x.note)}</div>`:''}<div class="crs">写真：${ps.map(p=>esc(p.cr)).join('／')}</div>${footH(x)}</div>`)}}
  if(x.nw==='dots'){const W=540,H=372,G=JSON.parse(fs.readFileSync(CFG.mapgeo||path.join(R,'links','townnotes','kansai.json'),'utf8')).pref.features;
    const bb=x.bb||CFG.bb||[134.55,34.05,136.3,35.3],k=Math.cos(34.7*Math.PI/180),sw=(bb[2]-bb[0])*k,sh=bb[3]-bb[1],sc=Math.min((W-20)/sw,(H-20)/sh),ox=(W-sw*sc)/2,oy=(H-sh*sc)/2;
    const P=(lng,lat)=>[(ox+(lng-bb[0])*k*sc).toFixed(1),(oy+(bb[3]-lat)*sc).toFixed(1)];
    const ring=r=>'M'+r.map(c=>P(c[0],c[1]).join(',')).join('L')+'Z';
    const paths=G.map(f=>{const g=f.geometry,ps=g.type==='Polygon'?[g.coordinates]:g.coordinates;return `<path d="${ps.map(p=>ring(p[0])).join('')}"/>`}).join('');
    const lab=(x.labs||[]).map(l=>{const q=P(l[2],l[1]);return `<text x="${q[0]}" y="${q[1]}">${esc(l[0])}</text>`}).join('');
    const dots=(x.pts||[]).map(p=>{const q=P(p[1],p[0]);return `<circle class="g" cx="${q[0]}" cy="${q[1]}" r="9"/><circle class="c" cx="${q[0]}" cy="${q[1]}" r="3.2"/>`}).join('');
    c.css=`.mp{position:relative;height:${H}px;flex:none;background:radial-gradient(120% 90% at 50% 40%,#1D2B52,#0B1020);overflow:hidden}
.mp svg{position:absolute;inset:0}.mp path{fill:#1A2647;stroke:#5E6E9C;stroke-width:.8}.mp .g{fill:#FFC94D;opacity:.28;filter:blur(3px)}.mp .c{fill:#FFE7A3}
.mp text{font:700 12px ZK;fill:#9AA8CF;letter-spacing:.1em}
.mp .t{position:absolute;left:20px;top:18px;z-index:2}
.cnt{position:absolute;right:18px;bottom:16px;z-index:3;color:#FFE7A3;text-align:right}
.cnt b{font:500 84px Jost;line-height:.85;letter-spacing:-.03em;text-shadow:0 0 24px rgba(255,201,77,.55)}.cnt s{text-decoration:none;font:700 18px ZK;margin-left:4px}
.cnt small{display:block;font:500 11px ZK;color:#C9D2EC;margin-top:6px}
.bd{flex:1;display:flex;flex-direction:column;padding:16px 22px 16px;gap:10px}
.bd h1{font-size:${hs}px}.bd .sp{flex:1}
.ls{display:grid;grid-template-columns:repeat(3,1fr);gap:2px 14px;font:500 13px ZK}.ls div{display:flex;justify-content:space-between;border-bottom:1px dotted #B9B2A6;padding:3px 0}.ls b{font:600 15px Jost}`;
    return {html:shell(x,c,`<div class="mp"><svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}">${paths}${lab}${dots}</svg><div class="t">${tagH(x,c)}</div>
<div class="cnt"><b>${esc(x.count)}</b><s>${esc(x.countu||'か所')}</s>${x.cntnote?`<small>${esc(x.cntnote)}</small>`:''}</div></div>
<div class="bd"><h1>${head(x.head)}</h1>${x.rows?`<div class="ls">${x.rows.map(r=>`<div><span>${esc(r[0])}</span><b>${esc(r[1])}</b></div>`).join('')}</div>`:''}<div class="sp"></div>
${x.note?`<div style="font:700 13.5px ZK;color:#14213D">${esc(x.note)}</div>`:''}${footH(x)}</div>`)}}
  // data：大きい数字と棒
  const rows=x.rows||[],mx=Math.max(...rows.map(r=>+String(r[1]).replace(/[^\d.]/g,'')||0),1);
  c.css=`.bd{flex:1;display:flex;flex-direction:column;padding:22px 22px 18px;gap:14px;background:linear-gradient(180deg,#F6F3EE,#EEE9E0)}
.bd h1{font-size:${hs}px}.bd .sp{flex:1}
.bg{display:flex;align-items:baseline;gap:8px;border-bottom:2px solid #111;padding-bottom:10px}.bg b{font:500 128px Jost;letter-spacing:-.03em;line-height:.9;color:${c.tag[0]}}.bg s{text-decoration:none;font:700 20px ZK}
.bars{display:flex;flex-direction:column;gap:14px}.bars div{display:grid;grid-template-columns:120px 1fr 90px;align-items:center;gap:12px;font:700 17px ZK}
.bars u{display:block;height:22px;background:#CFC9BF;text-decoration:none}.bars .me u{background:${c.tag[0]}}.bars i{font:600 20px Jost;font-style:normal;text-align:right}
.kv{display:flex;flex-direction:column}.kv div{display:flex;justify-content:space-between;padding:13px 0;border-bottom:1px solid #CFC9BF;font:500 16px ZK}.kv b{font:700 19px ZK}`;
  return {html:shell(x,c,`<div class="bd"><div>${tagH(x,c)}</div><h1>${head(x.head)}</h1><div class="sp"></div>${x.big?`<div class="bg"><b>${esc(x.big)}</b><s>${esc(x.unit||'')}</s></div>`:''}
${rows.length?`<div class="bars">${rows.map(r=>`<div class="${r[2]?'me':''}"><span>${esc(r[0])}</span><u style="width:${Math.max(3,Math.round((+String(r[1]).replace(/[^\d.]/g,'')||0)/mx*100))}%"></u><i>${esc(r[1])}</i></div>`).join('')}</div>`:''}
${x.kv?`<div class="kv">${x.kv.map(r=>`<div><span>${esc(r[0])}</span><b>${esc(r[1])}</b></div>`).join('')}</div>`:''}<div class="sp"></div>${footH(x)}</div>`)}}

async function render(specs){fs.mkdirSync(OUT,{recursive:true});const b=await chromium.launch();let n=0;
 for(const x of specs){if(!/^[a-z0-9-]+$/.test(x.name||'')){console.log('× name：',x.name);continue}
  if(x.nw==='photo'&&!(x.photo&&x.photo.cr)){console.log('× 写真のクレジットが無い：',x.name);continue}
  if(x.nw==='mosaic'&&(x.photos||[]).some(p=>!p.cr)){console.log('× 写真のクレジットが無い：',x.name);continue}
  if(x.nw==='map'&&!(x.ll&&x.ll.length===2)){console.log('× 地図の場所（ll）が無い：',x.name);continue}
  const ctx=await b.newContext({viewport:{width:540,height:675},deviceScaleFactor:2});const p=await ctx.newPage();let bad=true;
  for(const hs of [x.hs||40,36,33,30,27,24]){const H=HTML(x,hs);await p.setContent(H.html,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
   bad=await p.evaluate(()=>{const w=document.querySelector('.w');return [...document.querySelectorAll('h1 .ln,.facts b,.foot>span,.mast>span')].some(e=>e.scrollWidth>e.clientWidth+2||e.getBoundingClientRect().right>540-14)||w.scrollHeight>w.clientHeight+1});
   if(!bad)break}
  if(bad){console.log('× 見出しか事実の帯が入らない：',x.name);process.exitCode=1;await ctx.close();continue}
  if(x.nw==='map'){const ok=await p.evaluate(()=>[...document.querySelectorAll('.map img')].filter(i=>i.naturalWidth>0).length);if(!ok){console.log('× 地図が読めない：',x.name);process.exitCode=1;await ctx.close();continue}}
  await p.screenshot({path:path.join(OUT,`card-${x.name}.jpg`),type:'jpeg',quality:90});n++;await ctx.close();
  if(!process.env.OUT_DIR||process.env.OUT_DIR===CFG.out){const f=path.join(OUT,'cards.json');let j={};try{j=JSON.parse(fs.readFileSync(f,'utf8'))}catch(e){}j.items=j.items||{};
   j.items[`card-${x.name}`]={url:CFG.base+`card-${x.name}.jpg?v=`+Date.now().toString(36),made:jst().toISOString().slice(0,10)};fs.writeFileSync(f,JSON.stringify(j,null,1))}}
 await b.close();console.log(`作った ${n} 枚（NEWS）`)}
module.exports={render,HTML};
if(require.main===module)render([].concat(JSON.parse(fs.readFileSync(process.argv[2],'utf8'))));
