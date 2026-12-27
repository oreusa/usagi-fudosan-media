// 投稿の表紙の絵・12/20 夜〜「TOWN NOTE GLOW」の形（news.js の紙の形の次）。
// 12/20 21:29 owner「もっとお洒落に最先端なの工夫して」→ 紙の新聞の形をやめ、今の一流のアプリの見せ方にした：
//   暗い地＋分野の色の光のにじみ（メッシュグラデーション）・粒子の質感・すりガラスの箱を並べる（ベントー）・
//   細い大きな数字に分野の色のグラデーション・小さな英字ラベル（等幅）・光る点とリングのピン・暗い地図。
// 12/27 owner「hpとSNSもだけど、改善点ありそう？」→ HP と同じ見やすさの基準で直した：
//   絵は 540px で描き、スマホでは約0.72倍で見える → いちばん小さい字も 14px（スマホで約10px）から。題を主役にして、日付だけの大きな数字と下の空きをやめる。
//   催しは photo（HPの1件ページで目で見た会場の写真）があれば上半分に写真、無ければ題を大きく。
// spec は news.js と同じ（nw:'map'|'dots'|'data'|'photo'）。sora_card.js が nw のある行をここへ渡す。
// 関東 akari scripts/post_news2.js は写し（片方を直したら必ずもう片方へ）。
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
const WD=['SUN','MON','TUE','WED','THU','FRI','SAT'];
const jst=()=>new Date(Date.now()+9*3600e3);
// 分野の色（2色のグラデーション）：開店＝赤橙→金・閉店＝銀・催し＝紫→桃・数字＝青→水色・家＝緑→黄緑
const PAL={open:['#FF4D2E','#FFB443'],close:['#8E96A3','#E3E7ED'],event:['#7B61FF','#FF5FCB'],data:['#2F7BFF','#2BD9F5'],ie:['#12B886','#B5E83A']};
const NOISE=`url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>")`;
function day(x){const t=jst();let y=t.getUTCFullYear(),mo=t.getUTCMonth()+1,d=t.getUTCDate();const m=(x.name||'').match(/-(\d{2})(\d{2})-/);
  if(m){mo=+m[1];d=+m[2];if(mo<t.getUTCMonth()+1-6)y++}const w=new Date(Date.UTC(y,mo-1,d)).getUTCDay();return {y,mo,d,w}}
function tiles(ll,W,H,z,cy){const T=128,n=2**z,lat=ll[0]*Math.PI/180;const px=(ll[1]+180)/360*n*T,py=(1-Math.log(Math.tan(lat)+1/Math.cos(lat))/Math.PI)/2*n*T;
  const ox=px-W/2,oy=py-H*cy;const out=[];for(let tx=Math.floor(ox/T);tx<=Math.floor((ox+W)/T);tx++)for(let ty=Math.floor(oy/T);ty<=Math.floor((oy+H)/T);ty++)
  out.push(`<img src="https://cyberjapandata.gsi.go.jp/xyz/pale/${z}/${tx}/${ty}.png" style="left:${tx*T-ox}px;top:${ty*T-oy}px">`);return out.join('')}
const CSS=(c)=>{const [a,b]=c.p;return `${FONTS}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:540px;height:675px;overflow:hidden}
body{font-family:ZK,sans-serif;color:#F4F4F6;background:#09090C;-webkit-font-smoothing:antialiased;position:relative}
.glow{position:absolute;inset:-80px;filter:blur(50px);opacity:1;background:
 radial-gradient(42% 32% at 90% 6%,${a},transparent 70%),
 radial-gradient(36% 30% at 4% 58%,${b}aa,transparent 70%),
 radial-gradient(40% 30% at 70% 100%,${a}77,transparent 70%)}
.grain{position:absolute;inset:0;background-image:${NOISE};opacity:.16;mix-blend-mode:overlay;pointer-events:none;z-index:9}
.w{position:absolute;inset:0;display:flex;flex-direction:column;padding:20px 18px 18px;gap:12px;z-index:2}
.top{display:flex;justify-content:space-between;align-items:center;height:26px;flex:none}
.top .lg{display:flex;align-items:center;gap:9px;font:600 14px Jost;letter-spacing:.28em}
.top .lg i{width:24px;height:24px;border-radius:50%;background:url(${c.logo}) center/cover;box-shadow:0 0 0 1px rgba(255,255,255,.25)}
.top .dt{font:500 14px Jost;letter-spacing:.14em;color:#C2C2CB}
.g{background:linear-gradient(160deg,rgba(255,255,255,.10),rgba(255,255,255,.035));border:1px solid rgba(255,255,255,.12);border-radius:22px;
 box-shadow:inset 0 1px 0 rgba(255,255,255,.12),0 20px 40px -20px rgba(0,0,0,.6);backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);position:relative;overflow:hidden}
.chip{display:inline-flex;align-items:center;gap:8px;padding:7px 12px 7px 10px;border-radius:99px;background:rgba(10,10,14,.55);border:1px solid rgba(255,255,255,.16);
 backdrop-filter:blur(12px);font:600 14px Jost;letter-spacing:.16em;color:#fff;white-space:nowrap}
.chip i{width:8px;height:8px;border-radius:50%;background:${a};box-shadow:0 0 0 3px ${a}44,0 0 12px ${a}}
.chip b{font:700 15px ZK;letter-spacing:.04em;color:#fff;padding-left:8px;border-left:1px solid rgba(255,255,255,.2)}
h1{font-weight:700;line-height:1.2;letter-spacing:.01em;color:#fff}
h1 .ln{display:block;white-space:nowrap}
h1 em,.gr{font-style:normal;background:linear-gradient(100deg,${a},${b});-webkit-background-clip:text;background-clip:text;color:transparent}
.lb{font:600 14px Jost;letter-spacing:.18em;color:#B4B4BE;text-transform:uppercase}
.lbj{font:500 14px ZK;letter-spacing:.06em;color:#B4B4BE}
.num{font-family:Jost;font-weight:300;letter-spacing:-.04em;line-height:.9}
.ft{display:flex;justify-content:space-between;align-items:center;gap:10px;flex:none}
.ft .s{font:500 13px ZK;color:#A9A9B3;line-height:1.35;min-width:0}
.ft .go{display:inline-flex;align-items:center;gap:8px;white-space:nowrap;background:#fff;color:#0A0A0D;border-radius:99px;padding:8px 8px 8px 15px;font:700 14px ZK}
.ft .go u{text-decoration:none;width:22px;height:22px;border-radius:50%;background:linear-gradient(135deg,${a},${b});color:#fff;display:inline-flex;align-items:center;justify-content:center;font:600 12px Jost}
.cr{position:absolute;font:500 10.5px ZK;color:rgba(255,255,255,.88);text-shadow:0 1px 3px rgba(0,0,0,.7)}
.sp{flex:1}
`};
function shell(x,c,inner){const D=day(x);
  return `<!doctype html><html><head><meta charset="utf-8"><style>${CSS(c)}${c.css||''}</style></head><body><div class="glow"></div><div class="w">
<div class="top"><span class="lg"><i></i>TOWN NOTE</span><span class="dt">${String(D.mo).padStart(2,'0')}.${String(D.d).padStart(2,'0')} ${WD[D.w]} · ${esc(AREA)}</span></div>
${inner}</div><div class="grain"></div></body></html>`}
const chip=x=>`<span class="chip"><i></i>${esc(x.tag||'NEWS')}${x.tagjp?`<b>${esc(x.tagjp)}</b>`:''}</span>`;
const foot=x=>`<div class="ft"><span class="s">${esc(x.src||'')}</span><span class="go">${esc(REG)}の${esc(x.go||'開店閉店')}<u>→</u></span></div>`;
// 事実の箱：日付（大きな細い数字）・場所・時間
function bento(x){const c=[];
  if(x.big)c.push(`<div class="g bx d"><span class="lb">${esc(x.bigen||'OPEN')}</span><span class="num gr">${esc(x.big)}</span><span class="wd">${esc(x.wd?x.wd+'曜':'')}</span></div>`);
  const s=[];if(x.place)s.push(`<div class="g bx"><span class="lbj">場所</span><b>${esc(x.place)}</b></div>`);
  if(x.time)s.push(`<div class="g bx"><span class="lbj">${esc(x.timek||'時間')}</span><b>${esc(x.time)}</b></div>`);
  return `<div class="bn">${c.join('')}<div class="st">${s.join('')}</div></div>`}
const BCSS=`.bn{display:grid;grid-template-columns:1.05fr 1fr;gap:10px;flex:none}
.bx{padding:13px 15px;display:flex;flex-direction:column;gap:6px;min-width:0}
.bx b{font:700 19px ZK;white-space:nowrap;color:#fff}
.bx.d{justify-content:space-between}.bx.d .num{font-size:62px}.bx.d .wd{font:700 15px ZK;color:#D9D9E0}
.st{display:flex;flex-direction:column;gap:10px}.st .bx{flex:1;justify-content:center}`;

function HTML(x,hs){const kind=x.kind||(x.nw==='map'?(/CLOSE|閉/.test(x.tag||'')?'close':'open'):x.nw==='data'?(x.ie?'ie':'data'):'event');
  const c={p:PAL[kind],logo:b64(CFG.logoNight||CFG.logoDay||CFG.logo)};const [a,b]=c.p;
  if(x.nw==='map'){const W=504,H=hs>=35?262:hs>=29?226:200;
    c.css=`${BCSS}.mp{height:${H}px;flex:none}
.mp .tl{position:absolute;inset:0;filter:invert(1) grayscale(1) brightness(.5) contrast(1.4)}
.mp img{position:absolute;width:128px;height:128px}
.mp:before{content:"";position:absolute;inset:0;z-index:1;background:radial-gradient(60% 70% at 50% 52%,${a}33,transparent 70%),linear-gradient(180deg,rgba(9,9,12,.15),rgba(9,9,12,.55))}
.mp .c{position:absolute;left:14px;top:14px;z-index:3}
.pin{position:absolute;left:${W/2}px;top:${Math.round(H*.55)}px;z-index:2}
.pin s{position:absolute;border-radius:50%;border:1px solid ${a};text-decoration:none}
.pin s:nth-child(1){left:-70px;top:-70px;width:140px;height:140px;opacity:.25}
.pin s:nth-child(2){left:-44px;top:-44px;width:88px;height:88px;opacity:.5;background:${a}14}
.pin i{position:absolute;left:-10px;top:-10px;width:20px;height:20px;border-radius:50%;background:#fff;box-shadow:0 0 0 5px ${a},0 0 24px 6px ${a}}
.pin span{position:absolute;left:20px;top:-50px;white-space:nowrap;padding:6px 11px;border-radius:12px;background:rgba(255,255,255,.92);color:#0A0A0D;font:700 15px Jost,ZK;letter-spacing:.02em}
.mp .cr{right:14px;bottom:10px;z-index:3}
.hd{display:flex;flex-direction:column;gap:6px;padding:2px 4px}
.hd .br{font:700 16px ZK;color:#D0D0D8;letter-spacing:.06em}
.hd h1{font-size:${hs}px}
.cap{font:500 16px ZK;color:#E2E2E8;line-height:1.45;padding:0 4px}`;
    return {html:shell(x,c,`<div class="g mp"><div class="tl">${tiles(x.ll,W,H,x.z||16,.55)}</div><div class="c">${chip(x)}</div>
<div class="pin"><s></s><s></s><i></i><span>${esc(x.pin||'')}</span></div><span class="cr">地図：国土地理院</span></div>
<div class="hd">${x.brand?`<span class="br">${esc(x.brand)}</span>`:''}<h1>${head(x.head)}</h1></div>
${bento(x)}${x.cap?`<div class="cap">${esc(x.cap)}</div>`:''}<div class="sp"></div>${foot(x)}`)}}
  if(x.nw==='photo'){const P=x.photo;
    c.css=`${BCSS}.ph{height:300px;flex:none}.ph img{width:100%;height:100%;object-fit:cover}
.ph:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.25),transparent 35%,transparent 65%,rgba(0,0,0,.45))}
.ph .c{position:absolute;left:14px;top:14px;z-index:2}.ph .cr{right:14px;bottom:10px;z-index:2}
.hd{padding:2px 4px}.hd h1{font-size:${hs}px}`;
    return {html:shell(x,c,`<div class="g ph"><img src="${b64(P.im)}" style="object-position:${esc(P.pos||'50% 50%')}"><div class="c">${chip(x)}</div><span class="cr">写真：${esc(P.cr)}</span></div>
<div class="hd"><h1>${head(x.head)}</h1></div>${bento(x)}<div class="sp"></div>${foot(x)}`)}}
  if(x.nw==='dots'){const W=504,H=330,G=JSON.parse(fs.readFileSync(CFG.mapgeo||path.join(R,'links','townnotes','kansai.json'),'utf8')).pref.features;
    const bb=x.bb||CFG.bb||[134.55,34.05,136.3,35.3],k=Math.cos(34.7*Math.PI/180),sw=(bb[2]-bb[0])*k,sh=bb[3]-bb[1],sc=Math.min((W-10)/sw,(H-10)/sh),ox=(W-sw*sc)/2,oy=(H-sh*sc)/2;
    const P=(lng,lat)=>[(ox+(lng-bb[0])*k*sc).toFixed(1),(oy+(bb[3]-lat)*sc).toFixed(1)];
    const ring=r=>'M'+r.map(q=>P(q[0],q[1]).join(',')).join('L')+'Z';
    const paths=G.map(f=>{const g=f.geometry,ps=g.type==='Polygon'?[g.coordinates]:g.coordinates;return `<path d="${ps.map(p=>ring(p[0])).join('')}"/>`}).join('');
    const lab=(x.labs||[]).map(l=>{const q=P(l[2],l[1]);return `<text x="${q[0]}" y="${q[1]}">${esc(l[0])}</text>`}).join('');
    const dots=(x.pts||[]).map(p=>{const q=P(p[1],p[0]);return `<circle class="h" cx="${q[0]}" cy="${q[1]}" r="10"/><circle class="o" cx="${q[0]}" cy="${q[1]}" r="2.8"/>`}).join('');
    c.css=`.mpd{height:${H}px;flex:none;background:radial-gradient(80% 70% at 50% 45%,rgba(255,255,255,.05),transparent)}
.mpd svg{position:absolute;left:0;top:0}.mpd path{fill:rgba(255,255,255,.045);stroke:rgba(255,255,255,.22);stroke-width:.7}
.mpd .h{fill:url(#gl)}.mpd .o{fill:#fff}.mpd text{font:600 10.5px Jost,ZK;fill:#8E8E99;letter-spacing:.2em}
.mpd .c{position:absolute;left:14px;top:14px;z-index:3}
.cnt{position:absolute;right:18px;bottom:12px;z-index:3;text-align:right}
.cnt .num{font-size:112px;font-weight:200;display:block}.cnt small{font:700 16px ZK;color:#D9D9E0}
.hd{padding:0 4px}.hd h1{font-size:${hs}px}
.ls{display:grid;grid-template-columns:repeat(6,1fr);gap:8px;flex:none}
.ls .g{border-radius:14px;padding:8px 0 7px;text-align:center}.ls span{display:block;font:700 14px ZK;color:#C2C2CB}.ls b{font:400 22px Jost;color:#fff}
.nt{font:700 16px ZK;padding:0 4px}`;
    return {html:shell(x,c,`<div class="g mpd"><svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}"><defs><radialGradient id="gl"><stop offset="0" stop-color="${b}" stop-opacity=".95"/><stop offset=".35" stop-color="${a}" stop-opacity=".55"/><stop offset="1" stop-color="${a}" stop-opacity="0"/></radialGradient></defs>${paths}${lab}${dots}</svg>
<div class="c">${chip(x)}</div><div class="cnt"><span class="num gr">${esc(x.count)}</span><small>${esc(x.countu||'か所')}${x.cntnote?`　${esc(x.cntnote)}`:''}</small></div></div>
<div class="hd"><h1>${head(x.head)}</h1></div>${x.rows?`<div class="ls">${x.rows.map(r=>`<div class="g"><span>${esc(r[0])}</span><b>${esc(r[1])}</b></div>`).join('')}</div>`:''}
${x.note?`<div class="nt gr">${esc(x.note)}</div>`:''}<div class="sp"></div>${foot(x)}`)}}
  // 催し（棒が無い data）：上に写真、題を大きく、日付と事実は下の1段にまとめる
  if(x.nw==='data'&&!(x.rows||[]).length&&x.kv){const P=x.photo,kv=x.kv.slice(0,3),wide=t=>[...String(t)].reduce((n,ch)=>n+(ch<'\u2000'?.55:1),0),long=kv.length<3||kv.some(r=>wide(r[1])>7.4);
    c.css=`.ph{flex:1 1 296px;min-height:216px;max-height:330px}.ph img{position:absolute;inset:0}.ph img{width:100%;height:100%;object-fit:cover}
.ph:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.28),transparent 34%,transparent 70%,rgba(0,0,0,.5))}
.ph .c{position:absolute;left:14px;top:14px;z-index:2}.ph .cr{right:14px;bottom:10px;z-index:2}
.hd{display:flex;flex-direction:column;gap:18px;padding:${P?'4px 4px 0':'10px 4px 0'}}.hd h1{font-size:${P?hs:Math.round(hs*1.45)}px}
.dl{display:flex;align-items:baseline;gap:8px;padding:0 4px;flex:none;margin-top:${P?-2:14}px}.dl .num{font-size:${P?70:124}px;font-weight:300}.dl s{text-decoration:none;font:700 ${P?20:26}px ZK;color:#fff}
.cap{font:500 17px ZK;color:#E8E8EE;line-height:1.45;padding:0 4px;flex:none}
.kv{display:grid;grid-template-columns:${long?'1fr':`repeat(${kv.length},1fr)`};gap:${long?0:10}px;flex:none}
.kv .g{padding:12px 14px 13px;display:flex;flex-direction:column;gap:4px}
.kv.l{border-radius:22px;padding:4px 16px}.kv.l div{display:flex;gap:14px;align-items:baseline;padding:9px 0;border-top:1px solid rgba(255,255,255,.12)}.kv.l div:first-child{border-top:0}.kv.l .lbj{flex:0 0 auto;min-width:46px;white-space:nowrap}
.kv b{font:700 ${long?19:17}px ZK;color:#fff;white-space:nowrap}`;
    return {html:shell(x,c,`${P?`<div class="g ph"><img src="${b64(P.im)}" style="object-position:${esc(P.pos||'50% 50%')}"><div class="c">${chip(x)}</div><span class="cr">${esc(P.k||'会場の写真')}：${esc(P.cr)}</span></div>`:''}
<div class="hd">${P?'':`<div>${chip(x)}</div>`}<h1>${head(x.head)}</h1></div>${P?'':'<div class="sp"></div>'}
${x.big?`<div class="dl"><span class="num gr">${esc(x.big)}</span><s>${esc(x.unit||'')}</s></div>`:''}${x.cap?`<div class="cap">${esc(x.cap)}</div>`:''}${kv.length?`<div class="kv${long?' g l':''}">${kv.map(r=>long?`<div><span class="lbj">${esc(r[0])}</span><b>${esc(r[1])}</b></div>`:`<div class="g"><span class="lbj">${esc(r[0])}</span><b>${esc(r[1])}</b></div>`).join('')}</div>`:''}<div class="sp"></div>${foot(x)}`)}}
  // data：大きな細い数字＋光る棒（rows）か、箱（kv）
  const rows=x.rows||[],mx=Math.max(...rows.map(r=>+String(r[1]).replace(/[^\d.]/g,'')||0),1);
  c.css=`.hd{display:flex;flex-direction:column;gap:12px;padding:6px 4px 0}.hd h1{font-size:${hs}px}
.bg{padding:16px 18px 14px;flex:none}.bg .num{font-size:150px;font-weight:200;display:inline-block}.bg s{text-decoration:none;font:700 18px ZK;color:#D9D9E0;margin-left:6px}
.bars{display:flex;flex-direction:column;gap:16px;margin-top:18px}
.bars div{display:grid;grid-template-columns:128px 1fr 76px;align-items:center;gap:10px;font:700 17px ZK;color:#D9D9E0}
.bars u{display:block;height:10px;border-radius:99px;background:rgba(255,255,255,.14);text-decoration:none}
.bars .me u{background:linear-gradient(90deg,${a},${b});box-shadow:0 0 16px ${a}99}.bars i{font:400 21px Jost;font-style:normal;text-align:right;color:#fff}
.kv{display:grid;grid-template-columns:repeat(${Math.min((x.kv||[]).length||1,3)},1fr);gap:10px;flex:none}
.kv .g{padding:18px 14px;display:flex;flex-direction:column;gap:7px}.kv b{font:700 18px ZK;color:#fff;white-space:nowrap}`;
  return {html:shell(x,c,`<div class="hd"><div>${chip(x)}</div><h1>${head(x.head)}</h1></div>
${x.big?`<div class="g bg"><span class="lb">${esc(x.bigen||'NUMBER')}</span><br><span class="num gr">${esc(x.big)}</span><s>${esc(x.unit||'')}</s>
${rows.length?`<div class="bars">${rows.map(r=>`<div class="${r[2]?'me':''}"><span>${esc(r[0])}</span><u style="width:${Math.max(4,Math.round((+String(r[1]).replace(/[^\d.]/g,'')||0)/mx*100))}%"></u><i>${esc(r[1])}</i></div>`).join('')}</div>`:''}</div>`:''}
${x.kv?`<div class="kv">${x.kv.map(r=>`<div class="g"><span class="lbj">${esc(r[0])}</span><b>${esc(r[1])}</b></div>`).join('')}</div>`:''}<div class="sp"></div>${foot(x)}`)}}

async function render(specs){fs.mkdirSync(OUT,{recursive:true});const b=await chromium.launch();let n=0;
 for(const x of specs){if(!/^[a-z0-9-]+$/.test(x.name||'')){console.log('× name：',x.name);continue}
  if((x.nw==='photo'||x.photo)&&!(x.photo&&x.photo.cr)){console.log('× 写真のクレジットが無い：',x.name);continue}
  if(x.nw==='map'&&!(x.ll&&x.ll.length===2)){console.log('× 地図の場所（ll）が無い：',x.name);continue}
  const ctx=await b.newContext({viewport:{width:540,height:675},deviceScaleFactor:2});const p=await ctx.newPage();let bad=true;
  for(const hs of [x.hs||38,35,32,29,26,24]){await p.setContent(HTML(x,hs).html,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
   bad=await p.evaluate(()=>{const w=document.querySelector('.w');return [...document.querySelectorAll('h1 .ln,.bx b,.kv b,.ft>span,.top>span,.chip')].some(e=>e.scrollWidth>e.clientWidth+2||e.getBoundingClientRect().right>540-12)||w.scrollHeight>w.clientHeight+1});
   if(!bad)break}
  if(bad){console.log('× 見出しか箱が入らない：',x.name);process.exitCode=1;await ctx.close();continue}
  if(x.nw==='map'){const ok=await p.evaluate(()=>[...document.querySelectorAll('.mp img')].filter(i=>i.naturalWidth>0).length);if(!ok){console.log('× 地図が読めない：',x.name);process.exitCode=1;await ctx.close();continue}}
  await p.screenshot({path:path.join(OUT,`card-${x.name}.jpg`),type:'jpeg',quality:92});n++;await ctx.close();
  if(!process.env.OUT_DIR||process.env.OUT_DIR===CFG.out){const f=path.join(OUT,'cards.json');let j={};try{j=JSON.parse(fs.readFileSync(f,'utf8'))}catch(e){}j.items=j.items||{};
   j.items[`card-${x.name}`]={url:CFG.base+`card-${x.name}.jpg?v=`+Date.now().toString(36),made:jst().toISOString().slice(0,10)};fs.writeFileSync(f,JSON.stringify(j,null,1))}}
 await b.close();console.log(`作った ${n} 枚（GLOW）`)}
module.exports={render,HTML};
if(require.main===module)render([].concat(JSON.parse(fs.readFileSync(process.argv[2],'utf8'))));
