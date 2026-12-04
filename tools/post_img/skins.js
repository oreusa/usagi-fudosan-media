// 投稿の表紙の「着せ替え」（12/4 owner「投稿の画像とか工夫してもっと増やしたらお洒落に。目につくようなお洒落とかレパートリーめっちゃ増やしたり」）。
// sora_card.js の空の形に加えて、タイムラインで形がそろって見えないよう、まったく違う6つの見た目を足す。spec に skin を書くと使う（無ければ今の空の形）。
//   pop   ＝ノートの色の面に大きな白い字とまるいシール（速報・開店。いちばん目に止まる）
//   ticket＝クリーム色のチケット（催し・ライトアップ。左の半券に日付、右に時間と場所）
//   news  ＝新聞の号外（X の速報。明朝の太い見出し・赤い印・段組み）
//   sign  ＝駅の名前の看板（ひと駅しらべ・路線。うちの形で、鉄道会社の看板の写しではない）
//   neon  ＝夜のネオン（21時の枠。暗い地に光る字）
//   mag   ＝雑誌の表紙（写真の催し。写真いっぱいに縦書きの明朝）
// 数字・言葉は spec の物だけ（足さない）。はみ出しは sora_card.js と同じ見方で × にする。
const fs=require('fs'),path=require('path');
const esc=s=>String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const em=s=>esc(s).replace(/&lt;br&gt;/g,'<br>').replace(/&lt;em&gt;/g,'<em>').replace(/&lt;\/em&gt;/g,'</em>');
const flat=s=>String(s||'').replace(/<br>/g,'').replace(/<\/?em>/g,'');
const lines=s=>em(s).split('<br>').map(l=>`<span class="ln">${l}</span>`).join('');
const dt=b=>{const m=String(b||'').match(/^(\d{1,2})[./](\d{1,2})$/);return m?{mo:+m[1],d:+m[2]}:null};
const WD=['SUN','MON','TUE','WED','THU','FRI','SAT'],WJ=['日','月','火','水','木','金','土'];
const FONTS='<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800;900&family=Noto+Sans+JP:wght@400;500;700;800;900&family=Shippori+Mincho+B1:wght@600;700;800&family=Zen+Kaku+Gothic+New:wght@500;700;900&display=swap" rel="stylesheet">';
const BASE='*{box-sizing:border-box;margin:0}html,body{width:540px;height:675px;overflow:hidden}body{font-family:Inter,"Noto Sans JP",sans-serif;-webkit-font-smoothing:antialiased;position:relative}em{font-style:normal}.ln{display:block;white-space:nowrap}';
function wday(x,w){const d=dt(x.big);if(!d)return null;let y=w.y;if(d.mo<w.mo-6)y++;const t=new Date(Date.UTC(y,d.mo-1,d.d));return {...d,wj:WJ[t.getUTCDay()],we:WD[t.getUTCDay()]}}
// ctx = {w, nb:{nm,c:[a,b]}, logo:{d,n}, brand, area, region, b64}
function HTML(x,hs,ctx){const S=x.skin,n=ctx.nb,c0=n.c[0],c1=n.c[1],w=ctx.w;
  const td=new Date(Date.UTC(w.y,w.mo-1,w.d)),dl=`${WD[td.getUTCDay()]} ${w.mo}.${w.d}`;
  const en=String(x.en||'').replace(/　/g,' ').trim(),kv=x.kv||[],q=x.q||`${ctx.region}の${n.nm}は TOWN NOTE で`;
  const D=wday(x,w),bigTxt=D?`${D.mo}/${D.d}`:esc(x.big||'');
  let css='',bodyH='',nt=false;
  if(S==='pop'){
    css=`body{background:linear-gradient(150deg,${c0} 0%,${c1} 100%);color:#fff}
.bl{position:absolute;border-radius:50%;background:rgba(255,255,255,.12)}
.w{position:absolute;inset:0;padding:30px 30px 26px;display:flex;flex-direction:column}
.hd{display:flex;align-items:center;gap:10px;font:700 12.5px Inter;letter-spacing:.3em}.hd img{width:34px;height:34px;border-radius:50%;background:#fff}
.st{position:absolute;right:26px;top:84px;width:128px;height:128px;border-radius:50%;background:#FFE14D;color:#1d1d1f;display:grid;place-items:center;text-align:center;transform:rotate(-12deg);box-shadow:0 10px 24px rgba(0,0,0,.18);font:900 19px/1.05 Inter;letter-spacing:.02em;padding:10px}
.st small{display:block;font:800 11px "Noto Sans JP";margin-top:4px}
.pl{margin-top:26px;display:inline-flex;align-self:flex-start;height:30px;align-items:center;padding:0 14px;border-radius:99px;background:rgba(255,255,255,.22);font-weight:800;font-size:13px;white-space:nowrap}
h1{margin-top:auto;font:900 ${hs+8}px/1.22 "Zen Kaku Gothic New","Noto Sans JP";letter-spacing:.01em;text-shadow:0 4px 18px rgba(0,0,0,.12)}
h1 em{color:#FFE14D}
.dt{margin-top:14px;display:flex;align-items:baseline;gap:10px;white-space:nowrap}.dt b{font:900 92px/1 Inter;letter-spacing:-.04em}.dt span{font:800 20px "Noto Sans JP"}
.kv{margin-top:14px;display:flex;flex-wrap:wrap;gap:8px}.kv span{background:#fff;color:#1d1d1f;border-radius:12px;padding:8px 12px;font-size:12.5px;font-weight:700;white-space:nowrap}.kv span i{font-style:normal;opacity:.5;margin-right:6px;font-weight:600}
.q{margin-top:16px;height:44px;border-radius:99px;background:#111114;display:flex;align-items:center;justify-content:space-between;padding:0 8px 0 18px;font-size:12.5px;font-weight:700;white-space:nowrap}.q i{font-style:normal;width:30px;height:30px;border-radius:50%;background:#FFE14D;color:#111;display:grid;place-items:center;font:800 15px Inter}`;
    bodyH=`<div class="bl" style="width:420px;height:420px;right:-160px;top:-120px"></div><div class="bl" style="width:260px;height:260px;left:-90px;bottom:120px"></div>
<div class="w"><div class="hd"><img src="${ctx.logo.d}">${esc(ctx.brand)}</div>
<div class="st">${esc(en||'NEW')}${D?`<small>${D.mo}/${D.d}（${D.wj}）</small>`:''}</div>
${x.pill?`<div class="pl">${esc(x.pill)}</div>`:''}
<h1>${lines(x.head)}</h1>
${x.big?`<div class="dt"><b>${bigTxt}</b><span>${esc(x.unit||'')}</span></div>`:''}
${kv.length?`<div class="kv">${kv.slice(0,3).map(r=>`<span><i>${esc(r[0])}</i>${esc(r[1])}</span>`).join('')}</div>`:''}
<div class="q"><span>${esc(q)}</span><i>→</i></div></div>`}
  if(S==='ticket'){
    css=`body{background:radial-gradient(circle at 20% 15%,${c1}55 0,transparent 45%),radial-gradient(circle at 85% 90%,${c0}44 0,transparent 50%),#FBF4EA;color:#2a2320}
.w{position:absolute;inset:0;padding:30px 30px 26px;display:flex;flex-direction:column}
.hd{display:flex;align-items:center;gap:10px;font:700 12.5px Inter;letter-spacing:.3em}.hd img{width:34px;height:34px;border-radius:50%}
.ey{margin-top:24px;font:700 11px Inter;letter-spacing:.34em;color:${c0};white-space:nowrap}
h1{margin-top:10px;font:800 ${hs+8}px/1.3 "Shippori Mincho B1",serif;letter-spacing:.02em}h1 em{color:${c0}}
.ld{margin-top:12px;font:500 14px/1.7 "Noto Sans JP";opacity:.8}
.tk{margin-top:auto;display:flex;height:236px;filter:drop-shadow(0 14px 26px rgba(80,50,20,.18))}
.tk .a,.tk .b{background:#FFFDF8;position:relative}
.tk .a{flex:0 0 150px;border-radius:18px 0 0 18px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;border-right:2px dashed ${c0}66;background:linear-gradient(180deg,${c0},${c1});color:#fff}
.tk .a small{font:700 12px Inter;letter-spacing:.3em}.tk .a b{font:800 50px/1 Inter;letter-spacing:-.03em}.tk .a span{font:800 15px "Noto Sans JP"}
.tk .b{flex:1;border-radius:0 18px 18px 0;padding:18px 20px;display:flex;flex-direction:column;justify-content:center;gap:0;min-width:0}
.tk .b::before,.tk .b::after{content:"";position:absolute;left:-11px;width:20px;height:20px;border-radius:50%;background:#FBF4EA}.tk .b::before{top:-10px}.tk .b::after{bottom:-10px}
.tk .r{display:flex;flex-direction:column;padding:9px 0;border-bottom:1px solid rgba(42,35,32,.1)}.tk .r:last-child{border:0}
.tk .r i{font-style:normal;font:700 10px Inter;letter-spacing:.2em;opacity:.5}.tk .r b{font-size:14.5px;font-weight:800;white-space:nowrap}
.bc{margin-top:8px;height:22px;background:repeating-linear-gradient(90deg,#2a2320 0 2px,transparent 2px 4px,#2a2320 4px 5px,transparent 5px 9px);opacity:.75;border-radius:2px}
.q{margin-top:16px;font-size:13px;font-weight:700;text-align:center;white-space:nowrap}`;
    bodyH=`<div class="w"><div class="hd"><img src="${ctx.logo.d}">${esc(ctx.brand)}</div>
<div class="ey">${esc(en||'ADMISSION')}　·　${esc(x.pill||'')}</div>
<h1>${lines(x.head)}</h1>${x.lead?`<div class="ld">${esc(x.lead)}</div>`:''}
<div class="tk"><div class="a"><small>${D?D.we:''}</small><b>${bigTxt}</b><span>${esc(x.unit||'')}</span></div>
<div class="b">${kv.slice(0,3).map(r=>`<div class="r"><i>${esc(r[0])}</i><b>${esc(r[1])}</b></div>`).join('')}<div class="bc"></div></div></div>
<div class="q">${esc(q)}</div></div>`}
  if(S==='news'){
    css=`body{background:#F3EEE3;color:#141414}
body::before{content:"";position:absolute;inset:0;background:radial-gradient(rgba(0,0,0,.035) 1px,transparent 1px) 0 0/4px 4px}
.w{position:absolute;inset:0;padding:26px 30px 24px;display:flex;flex-direction:column}
.ms{display:flex;align-items:flex-end;justify-content:space-between;border-bottom:4px double #141414;padding-bottom:8px}
.ms b{font:800 30px/1 "Shippori Mincho B1",serif;letter-spacing:.06em}.ms span{font:600 11px Inter;letter-spacing:.18em;text-align:right;line-height:1.5}
.sb{display:flex;justify-content:space-between;font:600 11px "Noto Sans JP";padding:7px 0;border-bottom:1px solid #141414;white-space:nowrap}
.stp{position:absolute;right:30px;top:112px;width:96px;height:96px;border-radius:50%;border:4px solid #D7261E;color:#D7261E;display:grid;place-items:center;font:800 26px "Shippori Mincho B1";transform:rotate(10deg);background:rgba(243,238,227,.7)}
.ki{margin-top:22px;display:inline-flex;align-self:flex-start;background:#141414;color:#F3EEE3;font:800 13px "Noto Sans JP";padding:5px 10px;white-space:nowrap}
h1{margin-top:14px;font:800 ${hs+12}px/1.28 "Shippori Mincho B1",serif;letter-spacing:.01em}h1 em{color:#D7261E}
.ld{margin-top:14px;font:500 14px/1.8 "Noto Sans JP";column-count:2;column-gap:20px;column-rule:1px solid rgba(0,0,0,.25)}
.bx{margin-top:16px;display:flex;align-items:stretch;gap:0;border:2px solid #141414}
.bx .d{flex:0 0 auto;background:#141414;color:#F3EEE3;padding:12px 18px;display:flex;flex-direction:column;justify-content:center;white-space:nowrap}.bx .d b{font:800 46px/1 Inter;letter-spacing:-.02em}.bx .d span{font:700 13px "Noto Sans JP";margin-top:4px}
.bx .c{flex:1;display:grid;grid-template-columns:1fr;min-width:0}.bx .c div{padding:8px 14px;border-bottom:1px solid #141414;font-size:13px;font-weight:700;white-space:nowrap;overflow:hidden}.bx .c div:last-child{border:0}.bx .c i{font-style:normal;font-weight:500;opacity:.6;margin-right:8px;font-size:11px}
.sp{flex:1}
.ft{border-top:1px solid #141414;padding-top:9px;display:flex;justify-content:space-between;font:700 12.5px "Noto Sans JP";white-space:nowrap}.ft span:last-child{font:600 11px Inter;letter-spacing:.2em}`;
    bodyH=`<div class="w"><div class="ms"><b>TOWN NOTE 速報</b><span>${esc(ctx.area)}<br>${dl}</span></div>
<div class="sb"><span>${esc(x.pill||'')}</span><span>${esc(en)}</span></div>
<div class="stp">${esc(x.stamp||"新着")}</div>
<div class="ki">${esc(n.nm)}</div>
<h1>${lines(x.head)}</h1>
${x.lead?`<div class="ld">${esc(x.lead)}</div>`:''}<div class="sp"></div>
${x.big||kv.length?`<div class="bx">${x.big?`<div class="d"><b>${bigTxt}</b><span>${esc(x.unit||'')}</span></div>`:''}<div class="c">${kv.slice(0,3).map(r=>`<div><i>${esc(r[0])}</i>${esc(r[1])}</div>`).join('')}</div></div>`:''}
<div class="ft" style="margin-top:14px"><span>${esc(q)}</span><span>TOWN NOTE</span></div></div>`}
  if(S==='sign'){const sg=x.sign||{};
    css=`body{background:linear-gradient(180deg,#DCE6F2 0,#EEF2F7 55%,#C9D3DF 100%);color:#1d1d1f}
.w{position:absolute;inset:0;padding:30px 28px 26px;display:flex;flex-direction:column}
.hd{display:flex;align-items:center;gap:10px;font:700 12.5px Inter;letter-spacing:.3em}.hd img{width:34px;height:34px;border-radius:50%}
.ey{margin-top:20px;font:700 11px Inter;letter-spacing:.3em;color:${c0};white-space:nowrap}
.sg{margin-top:14px;background:#fff;border-radius:10px;box-shadow:0 18px 40px rgba(30,50,80,.22),0 0 0 6px #fff,0 0 0 8px #9AA8B8;overflow:hidden}
.sg .tp{padding:20px 0 12px;text-align:center}
.sg .tp small{display:block;font:700 13px "Noto Sans JP";opacity:.55;letter-spacing:.3em}
.sg .tp b{display:block;font:900 72px/1.1 "Zen Kaku Gothic New","Noto Sans JP";letter-spacing:.08em;white-space:nowrap}
.sg .ln2{height:14px;background:linear-gradient(90deg,${c0},${c1})}
.sg .nb{display:flex;justify-content:space-between;padding:10px 16px;font:700 15px "Noto Sans JP";white-space:nowrap}
h1{margin-top:22px;font:800 ${hs-4}px/1.4 "Noto Sans JP";letter-spacing:.01em}h1 em{color:${c0}}
.rw{margin-top:12px;display:flex;gap:10px}.rw div{flex:1;background:rgba(255,255,255,.8);border-radius:14px;padding:10px 12px;min-width:0}.rw div.me{background:${c0};color:#fff}
.rw small{display:block;font-size:11px;opacity:.7;white-space:nowrap}.rw b{font:800 22px Inter;letter-spacing:-.02em;white-space:nowrap}
.sp{flex:1}.cap{font-size:10.5px;opacity:.6;margin-top:8px}
.q{margin-top:12px;height:44px;border-radius:99px;background:#111114;color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 8px 0 18px;font-size:12.5px;font-weight:700;white-space:nowrap}.q i{font-style:normal;width:30px;height:30px;border-radius:50%;background:${c0};display:grid;place-items:center;font:800 15px Inter}`;
    bodyH=`<div class="w"><div class="hd"><img src="${ctx.logo.d}">${esc(ctx.brand)}</div>
<div class="ey">${esc(en)}　·　${esc(x.pill||'')}</div>
<div class="sg"><div class="tp"><small>${esc(sg.line||'')}</small><b>${esc(sg.name||'')}</b></div><div class="ln2"></div><div class="nb"><span>← ${esc(sg.left||'')}</span><span>${esc(sg.right||'')} →</span></div></div>
<h1>${lines(x.head)}</h1>
<div class="rw">${(x.rows||[]).slice(0,3).map(r=>`<div class="${r[3]?'me':''}"><small>${esc(r[1])}</small><b>${esc(r[2])}</b></div>`).join('')}</div>
<div class="sp"></div>${x.cap?`<div class="cap">${esc(x.cap)}</div>`:''}
<div class="q"><span>${esc(q)}</span><i>→</i></div></div>`}
  if(S==='neon'){nt=true;
    css=`body{background:#07070F;color:#fff}
body::before{content:"";position:absolute;inset:0;background:linear-gradient(rgba(255,255,255,.04) 1px,transparent 1px) 0 0/100% 27px,linear-gradient(90deg,rgba(255,255,255,.04) 1px,transparent 1px) 0 0/27px 100%;-webkit-mask-image:linear-gradient(180deg,transparent,#000 40%,#000 70%,transparent)}
.gl{position:absolute;width:460px;height:460px;border-radius:50%;filter:blur(90px);opacity:.45}
.w{position:absolute;inset:0;padding:30px 30px 26px;display:flex;flex-direction:column}
.hd{display:flex;align-items:center;gap:10px;font:700 12.5px Inter;letter-spacing:.3em}.hd img{width:34px;height:34px;border-radius:50%}
.ey{margin-top:30px;display:inline-flex;align-self:flex-start;border:1.5px solid ${c1};color:${c1};border-radius:99px;padding:6px 14px;font:700 11px Inter;letter-spacing:.3em;box-shadow:0 0 14px ${c1}88,inset 0 0 10px ${c1}55;white-space:nowrap}
h1{margin-top:18px;font:900 ${hs+4}px/1.3 "Zen Kaku Gothic New","Noto Sans JP"}h1 em{color:#fff;text-shadow:0 0 6px #fff,0 0 18px ${c1},0 0 36px ${c1},0 0 60px ${c0}}
.nm{margin-top:18px;font:900 104px/1 Inter;letter-spacing:-.04em;color:transparent;-webkit-text-stroke:2px ${c1};text-shadow:0 0 22px ${c1}aa;white-space:nowrap}.nm span{font:800 22px "Noto Sans JP";-webkit-text-stroke:0;color:#fff;text-shadow:none;margin-left:8px}
.sp{flex:1}
.kv{display:grid;gap:8px}.kv div{display:flex;gap:14px;border-bottom:1px solid rgba(255,255,255,.12);padding:8px 0;font-size:13.5px;font-weight:700;white-space:nowrap}.kv i{font-style:normal;flex:0 0 60px;opacity:.5;font-size:11.5px}
.q{margin-top:14px;height:44px;border-radius:99px;border:1.5px solid ${c1};box-shadow:0 0 16px ${c1}66;display:flex;align-items:center;justify-content:space-between;padding:0 8px 0 18px;font-size:12.5px;font-weight:700;white-space:nowrap}.q i{font-style:normal;width:30px;height:30px;border-radius:50%;background:${c1};color:#07070F;display:grid;place-items:center;font:800 15px Inter}`;
    const m=String(x.big||'').match(/^([+-]?[\d,.]+)(.*)$/);
    bodyH=`<div class="gl" style="background:${c0};left:-160px;top:-120px"></div><div class="gl" style="background:${c1};right:-200px;bottom:-140px"></div>
<div class="w"><div class="hd"><img src="${ctx.logo.n}">${esc(ctx.brand)}</div>
<div class="ey">${esc(en)}${x.pill?`　·　${esc(x.pill)}`:''}</div>
<h1>${lines(x.head)}</h1>
${x.big?`<div class="nm">${D?bigTxt:esc(m?m[1]:x.big)}<span>${esc((D?'':(m?m[2]:''))+(x.unit||''))}</span></div>`:''}
<div class="sp"></div>${kv.length?`<div class="kv">${kv.slice(0,3).map(r=>`<div><i>${esc(r[0])}</i>${esc(r[1])}</div>`).join('')}</div>`:''}
<div class="q"><span>${esc(q)}</span><i>→</i></div></div>`}
  if(S==='mag'){nt=true;const P=x.photo||{};
    css=`body{background:#111;color:#fff}
.ph{position:absolute;inset:0}.ph img{width:100%;height:100%;object-fit:cover;object-position:${esc(P.pos||'50% 50%')}}
.ph::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.45) 0,rgba(0,0,0,0) 28%,rgba(0,0,0,0) 50%,rgba(0,0,0,.72) 100%)}
.w{position:absolute;inset:0;padding:28px 30px 24px;display:flex;flex-direction:column}
.mt{display:flex;justify-content:space-between;align-items:flex-start}
.mt b{font:700 38px/1 "Shippori Mincho B1",serif;letter-spacing:.08em}.mt span{font:600 10.5px Inter;letter-spacing:.24em;text-align:right;line-height:1.6;opacity:.9}
.vt{position:absolute;right:30px;top:100px;writing-mode:vertical-rl;font:800 ${hs+10}px/1.35 "Shippori Mincho B1",serif;letter-spacing:.12em;text-shadow:0 2px 18px rgba(0,0,0,.55);max-height:400px}
.vt em{color:${c1}}
.sp{flex:1}
.ey{font:700 11px Inter;letter-spacing:.3em;opacity:.9;white-space:nowrap}
.dt{margin-top:6px;display:flex;align-items:baseline;gap:8px;white-space:nowrap}.dt b{font:700 64px/1 "Shippori Mincho B1",serif}.dt span{font:700 16px "Noto Sans JP"}
.kv{margin-top:8px;font-size:13px;font-weight:600;opacity:.95;white-space:nowrap}
.cr{margin-top:10px;font-size:9px;opacity:.75}`;
    bodyH=`<div class="ph">${P.im?`<img src="${ctx.b64(P.im)}">`:''}</div>
<div class="w"><div class="mt"><b>TOWN<br>NOTE</b><span>${esc(ctx.area)}<br>${dl}<br>${esc(x.pill||'')}</span></div>
<div class="vt">${em(x.head)}</div>
<div class="sp"></div><div class="ey">${esc(en)}</div>
${x.big?`<div class="dt"><b>${bigTxt}</b><span>${esc(x.unit||'')}</span></div>`:''}
${kv.length?`<div class="kv">${kv.slice(0,2).map(r=>`${esc(r[0])}　${esc(r[1])}`).join('　／　')}</div>`:''}
${P.cr?`<div class="cr">写真：${esc(P.cr)}</div>`:''}</div>`}
  return {nt,html:`<!doctype html><html><head><meta charset="utf-8">${FONTS}<style>${BASE}${css}</style></head><body>${bodyH}</body></html>`}}
// はみ出しを見る所（sora_card.js の見方に足す）
const WIDE='.ln,.dt,.nm,.kv span,.kv div,.q>span:first-child,.tk .r b,.bx .c div,.ft,.sg .tp b,.sg .nb,.rw b,.ey,.pl,.ms,.sb';
module.exports={HTML,WIDE,SKINS:['pop','ticket','news','sign','neon','mag']};
