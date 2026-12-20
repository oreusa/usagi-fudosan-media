// 投稿の表紙の絵・12/2〜 新しいHPの空（links/shin/sora.js）の形。
// 12/2 owner「hp変えたけど投稿画像のデザイン変えないの？」→ 見本 https://claude.ai/artifact/BFBxPatDG53N8uBjD9nyVi →「いいと思う・もうちょいレパートリーあったら面白い」
//   背景＝HPの sora.js そのもの（季節の空・雪・山・夜は星と月）。上に TOWN NOTE・ノートの色の札・「WED 12.2 — KANSAI」・太い見出し・白い表・黒い帯（HPの下のバー）。
//   空は投稿の時間で4つ：7時台まで＝朝焼け、8〜15時＝青空、16〜19時＝夕焼け、20時から＝夜。
//   型は中身で選ぶ：route（路線図）・floor（階）・grid（府県のマス）・photo（写真）・count（〜まで が7日以内＝カウントダウン）・rank（順位の表）・vs（2つくらべ）・poster（数字が主役）・list（表）。
// glass.js・zu.js と同じ spec・同じ出来上がり（OUT_DIR か CFG.out に card-<name>.jpg と cards.json）・同じ「作った N 枚」。はみ出す時は字を小さくし、それでも入らなければ作らない（×）。
// 関東 akari scripts/post_sora.js は写し（片方を直したら必ずもう片方へ）。
// 12/4〜 spec に skin（pop・ticket・news・sign・neon・mag）を書くと skins.js の着せ替えで描く。
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const CFG=require(process.env.CARD_CFG||'./card-config.js');
const R=CFG.root||path.join(__dirname,'..','..');
const OUT=process.env.OUT_DIR||CFG.out;
const SORA=fs.readFileSync(CFG.sora,'utf8');
const AREA=CFG.area||'KANSAI',REG=CFG.region||'関西';
const esc=s=>String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const head=s=>esc(s).split('&lt;br&gt;').map(l=>`<span class="ln">${l.replace(/&lt;em&gt;/g,'<em>').replace(/&lt;\/em&gt;/g,'</em>')}</span>`).join('');
const b64=f=>{f=path.isAbsolute(f)?f:path.join(R,f);const e=path.extname(f).slice(1).toLowerCase().replace('jpg','jpeg');return `data:image/${e};base64,`+fs.readFileSync(f).toString('base64')};
const LOGO={d:b64(CFG.logoDay||CFG.logo),n:b64(CFG.logoNight||CFG.logoDay||CFG.logo)};
// HPの4冊のノート（sora.js の COL・NM と同じ）。path はその冊のページの形（sora.js が冊を決める）
const NB={od:{nm:'おでかけ',c:['#E0613A','#FF9D73'],path:'/o/card'},ie:{nm:'家と土地',c:['#2F66D9','#7FA6FF'],path:'/machi/card'},ka:{nm:'おかいもの',c:['#14936F','#5ED3AE'],path:'/okaimono-card'},kt:{nm:'開店閉店',c:['#8656D9','#B892FF'],path:'/kaiten/card'}};
const WD=['SUN','MON','TUE','WED','THU','FRI','SAT'];
const jst=()=>new Date(Date.now()+9*3600e3);
function notebook(x){if(x.nb&&NB[x.nb])return x.nb;const s=(x.name||'')+' '+(x.en||'');
  if(/^(open|dekiru|sokuhou|kaiten|heiten|close)|NEW OPEN|POP UP|CLOSE|RENEWAL|開店|閉店/i.test(s))return 'kt';
  if(/^(okaimono|nesage|honto|bf|furusato)|SHOPPING|SALE|BLACK FRIDAY/i.test(s))return 'ka';
  if(/^(odekake|photo|ill|koyo|light)|ODEKAKE|WEEKEND|LIGHT UP|ILLUMINATION|EVENT|AUTUMN|WINTER|CHRISTMAS|OUTING/i.test(s))return 'od';
  return 'ie'}
// 投稿の日付と時刻：名前の -MMDD- と最後の枠（関東 -HHMM／関西 -n1 や -x0930 は予定表で引く）
function when(x){const t=jst();let y=t.getUTCFullYear(),mo=t.getUTCMonth()+1,d=t.getUTCDate(),h=x.hour!=null?+x.hour:null;
  const m=(x.name||'').match(/-(\d{2})(\d{2})-([a-z]?\d+)$/);
  if(m){mo=+m[1];d=+m[2];if(mo<t.getUTCMonth()+1-6)y++;const s=m[3];
    if(h==null&&/^\d{4}$/.test(s))h=+s.slice(0,2);
    if(h==null&&/^x\d{2}/.test(s))h=+s.slice(1,3);
    if(h==null&&CFG.sched){try{const day=`${y}-${String(mo).padStart(2,'0')}-${String(d).padStart(2,'0')}`;let S=JSON.parse(fs.readFileSync(path.join(R,CFG.sched,day+'.json'),'utf8'));S=Array.isArray(S)?S:(S.posts||[]);
      const r=S.find(r=>r.slot===s);if(r&&r.time)h=+String(r.time).slice(0,2)}catch(e){}}}
  return {y,mo,d,h}}
const isNight=(x,w)=>x.night!=null?!!x.night:(CFG.night&&CFG.night.test(x.name||''))||(w.h!=null&&w.h>=20);
const sky=(w,nt)=>nt?'':w.h==null?'':w.h<8?'asa':w.h>=16?'yu':'';
// 12.04 のような日付は HP と同じ 12/4 に
const dt=b=>{const m=String(b||'').match(/^(\d{1,2})[./](\d{1,2})$/);return m?`${+m[1]}/${+m[2]}`:String(b==null?'':b)};
const isDate=b=>/^(\d{1,2})[./](\d{1,2})$/.test(String(b||''));
const num=v=>{const m=String(v||'').replace(/,/g,'').match(/-?\d+(\.\d+)?/);return m?+m[0]:NaN};
function lay(x,w){if(x.lay)return x.lay;if(x.kind)return x.kind;if(x.photo)return 'photo';
  const rows=x.rows||[];
  if(rows.length===2&&rows.every(r=>!isNaN(num(r[2]))))return 'vs';
  if(rows.length&&rows.every(r=>!isNaN(num(r[2]))))return 'rank';
  if(isDate(x.big)&&/まで/.test(x.unit||'')){const l=left(x,w);if(l>=0&&l<=6)return 'count'}
  if(x.big&&!isDate(x.big))return 'poster';
  return 'list'}
function left(x,w){const m=String(x.big).match(/^(\d{1,2})[./](\d{1,2})$/);if(!m)return -1;let y=w.y;if(+m[1]<w.mo-6)y++;
  return Math.round((Date.UTC(y,+m[1]-1,+m[2])-Date.UTC(w.y,w.mo-1,w.d))/864e5)}
function body(x,L,w,C,n,nt){
  const cap=x.cap?`<div class="cap">${esc(x.cap)}</div>`:'';
  const big=x.big?`<div class="big"><b>${esc(dt(x.big))}</b><span>${esc(x.unit||'')}</span>${x.after?`<small>${esc(x.after)}</small>`:''}</div>`:'';
  const kv=r=>`<div class="r"><span class="k">${esc(r[0])}</span><span class="v">${esc(r[1])}</span></div>`;
  if(L==='route'){const st=x.stations||[],mx=Math.max(...st.map(a=>+a[1]||0),1);
    return `<div class="sp"></div><div class="pn"><div class="rt${st.length>7?' sm':''}">${st.map(a=>`<div class="st${a[3]?' me':''}"><span class="dot"></span><span class="nm">${esc(a[0])}</span><span class="bw"><u style="width:${Math.max(2,Math.round((+a[1]||0)/mx*100))}%"></u></span><span class="nu">${(+a[1]||0).toLocaleString('en-US')}</span><span class="rk">${esc(a[2])}位</span></div>`).join('')}</div></div>${cap}`}
  if(L==='floor')return `<div class="sp"></div><div class="pn">${(x.floors||[]).map(f=>`<div class="r${f[2]?' me':''}"><span class="k fl">${esc(f[0])}</span><span class="v">${esc([].concat(f[1]).join('・'))}</span></div>`).join('')}</div>${x.foot?`<div class="cap">${esc(x.foot)}</div>`:cap}`;
  if(L==='grid')return `<div class="sp"></div><div class="gd">${(x.cells||[]).map(c=>`<div><small>${esc(c[0])}</small><b>${esc(c[1])}</b><span>${esc(c[2]||'')}</span></div>`).join('')}</div>${cap}`;
  if(L==='photo'){const P=x.photo;return `<div class="ph"><img src="${b64(P.im)}" style="object-position:${esc(P.pos||'50% 50%')}"><span class="cr">写真：${esc(P.cr)}</span></div>${big}<div class="sp"></div>${x.cap?`<div class="pn"><div class="r"><span class="v n1">${esc(x.cap)}</span></div></div>`:''}`}
  if(L==='count'){const l=left(x,w);const days=[...Array(7)].map((_,i)=>{const t=new Date(Date.UTC(w.y,w.mo-1,w.d+i));return {w:WD[t.getUTCDay()],d:t.getUTCDate(),c:i===0?'td':i===l?'on':i>l?'past':''}});
    return `<div class="cd"><b>${l===0?'<em>きょう</em>まで':`あと<em>${l}</em>日`}</b><span>${esc(dt(x.big))}${esc(x.unit||'')}</span></div><div class="sp"></div><div class="pn"><div class="wk">${days.map(d=>`<div class="${d.c}"><span>${d.w}</span><b>${d.d}</b>${d.c==='on'?'<i>最後</i>':''}</div>`).join('')}</div>${x.cap?`<div class="r"><span class="v n1">${esc(x.cap)}</span></div>`:''}</div>`}
  if(L==='vs'){const r=x.rows,hi=r.findIndex(a=>a[3]),on=hi>=0?hi:(num(r[0][2])>=num(r[1][2])?0:1),d=Math.abs(num(r[0][2])-num(r[1][2])),u=(String(r[on][2]).match(/[^\d,.\s+-]+$/)||[''])[0];
    return `<div class="sp"></div><div class="vs">${r.map((a,i)=>{const m=String(a[2]).match(/^([+-]?[\d,.]+)(.*)$/)||[0,a[2],''];return `<div class="${i===on?'on':''}"><small>${/^\d+$/.test(a[0])?'&nbsp;':esc(a[0])}</small><h3>${esc(a[1])}</h3><b>${esc(m[1])}<span>${esc(m[2])}</span></b></div>`}).join('')}</div>${isNaN(d)?'':`<span class="df">${esc(r[on][1])}が ${d.toLocaleString('en-US')}${esc(u)} 多い</span>`}${cap}`}
  if(L==='rank'){const mx=Math.max(...x.rows.map(r=>Math.abs(num(r[2]))||0),1);
    return `${big}<div class="sp"></div><div class="pn">${x.rows.slice(0,5).map(r=>`<div class="r rk${r[3]?' me':''}"><span class="k">${esc(r[0])}</span><span class="v">${esc(r[1])}<u style="width:${Math.max(3,Math.round(Math.abs(num(r[2]))/mx*100))}%"></u></span><span class="n">${esc(r[2])}</span></div>`).join('')}</div>${cap}`}
  if(L==='poster'){const m=String(x.big).match(/^([+-]?[\d,.]+)(.*)$/)||[0,x.big,''];
    return `<div class="ps"><div class="n${String(m[1]).length>6?' s':''}">${esc(m[1])}<span>${esc((m[2]||'')+(x.unit||''))}</span></div><div class="ln"></div>${x.cap?`<div class="t">${esc(x.cap)}</div>`:''}</div><div class="sp"></div>`}
  // list：大きい日付・数字＋白い表（rows が [名, 値] の時は表、無い時は cap を1行）
  const rows=(x.kv||[]);return `${big}<div class="sp"></div>${rows.length||x.cap?`<div class="pn">${rows.map(kv).join('')}${!rows.length&&x.cap?`<div class="r"><span class="v n1">${esc(x.cap)}</span></div>`:''}</div>`:''}`}
// 12/4 着せ替え（skins.js）。spec に skin がある時だけ
const SK=require('./skins.js');
function SKHTML(x,hs){const w=when(x),k=notebook(x),r=SK.HTML(x,hs,{w,nb:NB[k],logo:LOGO,brand:CFG.brand||'TOWN NOTE',area:AREA,region:REG,b64});return {L:'skin-'+x.skin,k,nt:r.nt,html:r.html}}
function HTML(x,hs){const w=when(x),nt=isNight(x,w),k=notebook(x),n=NB[k],C=n.c[nt?1:0],L=lay(x,w),sk=sky(w,nt);
  const t=new Date(Date.UTC(w.y,w.mo-1,w.d)),dl=`${WD[t.getUTCDay()]} ${w.mo}.${w.d} — ${AREA}`;
  const en=String(x.en||'').replace(/^(KANSAI|KANTO)\s*(TOWN\s*)?(NOTE)?\s*/,'').replace(/　/g,' ').trim();
  const bar=x.q||x.bar||`${REG}の${n.nm}は TOWN NOTE で`;
  return {L,k,nt,html:`<!doctype html><html class="${nt?'nt':''} ${sk}"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+JP:wght@400;500;700;800;900&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0}
html,body{width:540px;height:675px;overflow:hidden}
body{font-family:Inter,"Noto Sans JP",sans-serif;-webkit-font-smoothing:antialiased;color:#1d1d1f;background:${nt?'linear-gradient(180deg,#16284D 0,#0E1A36 60%,#0A1226 100%)':'#F4F7FB'};position:relative}
html.nt body{color:#fff}
#sora{height:675px!important;-webkit-mask-image:linear-gradient(180deg,#000 0,#000 70%,transparent 100%)!important;mask-image:linear-gradient(180deg,#000 0,#000 70%,transparent 100%)!important}
#toki{position:absolute;left:0;right:0;top:0;height:675px;z-index:1;pointer-events:none}
#toki.asa{background:linear-gradient(180deg,rgba(150,120,200,.18) 0,rgba(255,170,175,.38) 38%,rgba(255,200,165,.42) 62%,rgba(255,236,215,.15) 85%,transparent 100%)}
#toki.yu{background:linear-gradient(180deg,rgba(60,55,140,.42) 0,rgba(200,100,140,.38) 32%,rgba(255,140,90,.48) 55%,rgba(255,196,130,.34) 75%,transparent 100%)}
.w{position:absolute;inset:0;z-index:2;padding:26px 28px 24px;display:flex;flex-direction:column}
.hd{display:flex;align-items:center;gap:10px}
.hd img{width:34px;height:34px;border-radius:50%;box-shadow:0 2px 10px rgba(0,0,0,.12)}
.hd b{font:600 12.5px Inter;letter-spacing:.3em}
.chips{display:flex;gap:8px;margin-top:20px;white-space:nowrap}
.chip{display:inline-flex;align-items:center;gap:7px;height:30px;padding:0 13px;border-radius:99px;font-size:12.5px;font-weight:700;background:${nt?'#17161f':'#fff'};color:${C};border:1px solid ${C}44;flex:none}
.chip i{width:7px;height:7px;border-radius:9px;background:${C};box-shadow:0 0 10px ${C}}
.chip.p{color:inherit;font-weight:500;background:${nt?'rgba(22,22,34,.62)':'rgba(255,255,255,.8)'};border-color:${nt?'rgba(255,255,255,.14)':'rgba(29,29,31,.1)'};overflow:hidden;text-overflow:clip;flex:0 1 auto}
.dl{margin-top:22px;font:600 10.5px Inter;letter-spacing:.24em;opacity:.75;white-space:nowrap}
h1{margin-top:8px;font-family:"Noto Sans JP";font-weight:800;font-size:${hs}px;line-height:1.32;letter-spacing:.01em}
h1 .ln{display:block;white-space:nowrap}
h1,.hd b{text-shadow:0 0 18px ${nt?'rgba(0,0,10,.6)':'rgba(255,255,255,.75)'}}
h1 em{font-style:normal;color:${C}}
.yu .hd b,.yu .dl,.yu h1,.yu .big,.yu .cd,.yu .ps{color:#fff;text-shadow:0 1px 14px rgba(60,30,60,.45)}
.yu h1 em,.yu .cd em{color:#fff;background:linear-gradient(transparent 64%,${n.c[0]}aa 64%,${n.c[0]}aa 92%,transparent 92%)}
.big{margin-top:14px;display:flex;align-items:baseline;gap:6px;white-space:nowrap}
.big b{font:700 50px Inter;letter-spacing:-.02em;line-height:1}
.big span{font-size:15px;font-weight:700}
.big small{margin-left:8px;font-size:12.5px;opacity:.7}
.sp{flex:1;min-height:8px}
.pn{border-radius:20px;background:${nt?'rgba(22,22,34,.62)':'rgba(255,255,255,.9)'};border:1px solid ${nt?'rgba(255,255,255,.12)':'rgba(29,29,31,.06)'};-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);padding:4px 18px;box-shadow:0 10px 30px ${nt?'rgba(0,0,0,.25)':'rgba(40,60,110,.10)'}}
.r{display:flex;gap:14px;padding:12px 0;border-bottom:1px solid ${nt?'rgba(255,255,255,.1)':'rgba(29,29,31,.08)'};font-size:13.5px;line-height:1.5;align-items:center}
.r:last-child{border:0}
.r .k{flex:0 0 64px;font-size:11.5px;opacity:.55}
.r .k.fl{flex:0 0 44px;font:700 14px Inter;opacity:1;color:${C}}
.r.me .v{color:${C}}
.r .v{flex:1;font-weight:700;min-width:0}
.r .v.n1{font-weight:600;line-height:1.6}
.r.rk .k{flex:0 0 26px;font:700 13px Inter;color:${C};opacity:1}
.r.rk .v{display:flex;flex-direction:column;gap:6px;white-space:nowrap}
.r.rk .v u{display:block;height:5px;border-radius:5px;background:linear-gradient(90deg,${n.c[0]},${n.c[1]});text-decoration:none}
.r.rk .n{font:700 15px Inter;white-space:nowrap}
.r.rk.me .n{color:${C}}
.cap{margin-top:10px;font-size:10.5px;line-height:1.5;opacity:.6}
.bar{margin-top:14px;flex:none;height:44px;border-radius:99px;background:${nt?'rgba(255,255,255,.94)':'#111114'};color:${nt?'#111':'#fff'};display:flex;align-items:center;justify-content:space-between;gap:10px;padding:0 8px 0 18px;font-size:12.5px;font-weight:700;letter-spacing:.04em;white-space:nowrap}
.bar>span:first-child{overflow:hidden}
.bar .a{flex:none;width:30px;height:30px;border-radius:50%;background:${C};display:grid;place-items:center;color:#fff;font:700 15px Inter}
.ps{margin-top:22px}
.ps .n{font:700 104px/1 Inter;letter-spacing:-.04em;display:flex;align-items:baseline;gap:6px;white-space:nowrap}
.ps .n.s{font-size:76px}
.ps .n span{font:800 24px "Noto Sans JP";letter-spacing:0}
.ps .ln{height:6px;width:120px;border-radius:6px;background:linear-gradient(90deg,${n.c[0]},${n.c[1]});margin:14px 0 10px}
.ps .t{font-size:15px;font-weight:700;line-height:1.6}
.ph{position:relative;margin-top:14px;border-radius:22px;overflow:hidden;aspect-ratio:3/2;flex:none;box-shadow:0 14px 34px rgba(0,0,0,.3);border:1px solid rgba(255,255,255,.18)}
.ph img{width:100%;height:100%;object-fit:cover;display:block}
.ph .cr{position:absolute;right:10px;bottom:8px;left:10px;text-align:right;font-size:9px;color:#fff;opacity:.9;text-shadow:0 1px 4px #000}
.rt{padding:8px 0 8px 4px}
.rt .st{display:flex;align-items:center;gap:12px;height:34px;position:relative}
.rt.sm .st{height:27px}.rt.sm .nm{font-size:12.5px}
.rt .st::before{content:"";position:absolute;left:9px;top:0;bottom:0;width:3px;background:${n.c[0]}55}
.rt .st:first-child::before{top:50%}.rt .st:last-child::before{bottom:50%}
.rt .dot{position:relative;z-index:1;flex:0 0 21px;height:21px;border-radius:50%;background:${nt?'#17161f':'#fff'};border:3px solid ${n.c[0]}}
.rt.sm .dot{flex-basis:17px;height:17px;margin:0 2px}
.rt .st.me .dot{background:${C};box-shadow:0 0 12px ${C}}
.rt .nm{flex:0 0 96px;font-size:14px;font-weight:700;white-space:nowrap}
.rt .st.me .nm,.rt .st.me .nu{color:${C}}
.rt .bw{flex:1;height:7px;border-radius:7px;background:${nt?'rgba(255,255,255,.08)':'rgba(29,29,31,.06)'};overflow:hidden}
.rt .bw u{display:block;height:100%;border-radius:7px;background:linear-gradient(90deg,${n.c[0]},${n.c[1]})}
.rt .nu{flex:0 0 70px;text-align:right;font:600 13px Inter}
.rt .rk{flex:0 0 32px;text-align:right;font:700 12px Inter;opacity:.55;white-space:nowrap}
.rt .st.me .rk{opacity:1;color:${C}}
.cd{margin-top:16px;display:flex;align-items:baseline;gap:8px;white-space:nowrap}
.cd b{font:800 88px/1 "Noto Sans JP";letter-spacing:-.02em}
.cd b em{font-style:normal;color:${C}}
.cd span{font-size:16px;font-weight:700}
.wk{display:grid;grid-template-columns:repeat(7,1fr);gap:6px;padding:14px 0 6px}
.wk div{display:flex;flex-direction:column;align-items:center;gap:6px;padding:10px 0;border-radius:14px;font:600 11px Inter}
.wk div b{font:700 19px Inter}
.wk div.past{opacity:.35}.wk div.td{outline:2px solid ${C};outline-offset:-2px}
.wk div.on{background:linear-gradient(160deg,${n.c[0]},${n.c[1]});color:#fff}
.wk div.on i{font-style:normal;font-size:10px;font-weight:800;font-family:"Noto Sans JP"}
.wk+.r{border-top:1px solid ${nt?'rgba(255,255,255,.1)':'rgba(29,29,31,.08)'}}
.vs{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.vs>div{border-radius:20px;padding:18px 16px;background:${nt?'rgba(22,22,34,.62)':'rgba(255,255,255,.9)'};border:1px solid ${nt?'rgba(255,255,255,.12)':'rgba(29,29,31,.06)'};backdrop-filter:blur(14px);min-width:0}
.vs .on{border:2px solid ${C};box-shadow:0 0 30px ${C}55}
.vs small{font-size:11px;opacity:.6}.vs h3{font-size:22px;font-weight:800;margin:4px 0 10px;white-space:nowrap}
.vs .on h3{color:${C}}
.vs b{font:700 34px Inter;letter-spacing:-.02em;white-space:nowrap}.vs b span{font:700 13px "Noto Sans JP"}
.df{align-self:center;margin:12px auto 0;display:inline-flex;align-items:center;height:34px;padding:0 16px;border-radius:99px;background:${C};color:#fff;font-weight:800;font-size:14px;white-space:nowrap}
.gd{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px}
.gd div{border-radius:18px;padding:14px 12px;background:${nt?'rgba(22,22,34,.62)':'rgba(255,255,255,.9)'};border:1px solid ${nt?'rgba(255,255,255,.12)':'rgba(29,29,31,.06)'};display:flex;flex-direction:column;gap:4px;min-width:0}
.gd small{font-size:11px;opacity:.6}.gd b{font:700 22px Inter;color:${C};white-space:nowrap}.gd span{font-size:11px;font-weight:600;line-height:1.4}
</style></head><body>
${sk?`<div id="toki" class="${sk}"></div>`:''}<div class="w">
<div class="hd"><img src="${nt?LOGO.n:LOGO.d}"><b>${esc(CFG.brand||'TOWN NOTE')}</b></div>
<div class="chips"><span class="chip"><i></i>${n.nm}</span>${x.pill?`<span class="chip p">${esc(x.pill)}</span>`:''}</div>
<div class="dl">${dl}${en?`　·　${esc(en)}`:''}</div>
<h1>${head(x.head||'')}</h1>
${body(x,L,w,C,n,nt)}
<div class="bar"><span>${esc(bar)}</span><span class="a">→</span></div>
</div>
<script>${SORA}</script></body></html>`}}
async function render(specs){fs.mkdirSync(OUT,{recursive:true});
 const b=await chromium.launch();let n=0;
 for(const x of specs){if(!/^[a-z0-9-]+$/.test(x.name||'')){console.log('× name：',x.name);continue}
  if(x.photo&&!x.photo.cr){console.log('× 写真のクレジットが無い：',x.name);continue}
  const ctx=await b.newContext({viewport:{width:540,height:675},deviceScaleFactor:2,reducedMotion:'reduce'});const p=await ctx.newPage();
  let bad=true,H;
  for(const hs of [x.hs&&x.hs<=40?x.hs:36,33,30,27,24]){H=x.skin?SKHTML(x,hs):HTML(x,hs);
   await p.unrouteAll().catch(()=>{});await p.route('http://card.local/**',r=>r.fulfill({contentType:'text/html; charset=utf-8',body:H.html}));
   await p.goto('http://card.local'+NB[H.k].path,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
   if(x.skin){bad=await p.evaluate(sel=>{const w=document.querySelector('.w');const wide=[...document.querySelectorAll(sel)].some(e=>e.scrollWidth>e.clientWidth+2||e.getBoundingClientRect().right>540-18||e.getBoundingClientRect().left<18);
    const vt=document.querySelector('.vt');const vbad=vt&&(vt.getBoundingClientRect().left<200||vt.scrollHeight>vt.clientHeight+2);
    return wide||vbad||w.scrollHeight>w.clientHeight+1},SK.WIDE);if(!bad)break;continue}
   bad=await p.evaluate(()=>{const w=document.querySelector('.w'),bar=document.querySelector('.bar').getBoundingClientRect();
    const wide=[...document.querySelectorAll('h1 .ln,.big,.cd,.ps .n,.r .v,.rt .nm,.vs h3,.vs b,.gd b,.bar>span:first-child,.dl,.chips')].some(e=>e.scrollWidth>e.clientWidth+2||e.getBoundingClientRect().right>540-20);
    return wide||w.scrollHeight>w.clientHeight+1||bar.bottom>675-16});
   if(!bad)break}
  if(bad){console.log('× 見出しか表が入らない：',x.name);process.exitCode=1;await ctx.close();continue}
  await p.screenshot({path:path.join(OUT,`card-${x.name}.jpg`),type:'jpeg',quality:90});n++;await ctx.close();
  if(!process.env.OUT_DIR||process.env.OUT_DIR===CFG.out){const f=path.join(OUT,'cards.json');let j={};try{j=JSON.parse(fs.readFileSync(f,'utf8'))}catch(e){}j.items=j.items||{};
   j.items[`card-${x.name}`]={url:CFG.base+`card-${x.name}.jpg?v=`+Date.now().toString(36),made:jst().toISOString().slice(0,10)};fs.writeFileSync(f,JSON.stringify(j,null,1))}}
 await b.close();console.log(`作った ${n} 枚`)}
module.exports={render,HTML,SKHTML};
// 12/20〜 spec に nw（map・dots・data・photo・mosaic）がある行は news2.js（12/20 夜〜 GLOW の形。紙の形は news.js）で描く
if(require.main===module||process.env.SORA_RUN==='1'){const A=[].concat(JSON.parse(fs.readFileSync(process.argv[2],'utf8')));const nw=A.filter(x=>x.nw),rest=A.filter(x=>!x.nw);
 (async()=>{if(rest.length)await render(rest);if(nw.length)await require('./news2.js').render(nw)})()}
