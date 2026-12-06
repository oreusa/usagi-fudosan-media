// 12/6 21:44 owner「ニュースの投稿画像なんにもオシャレじゃねぇ、もっと工夫しろよ」
// 開店・閉店・催しのニュースを「写真が主役」の5つの形で描く（字だけの新聞の形をやめる）。
//   cover : 写真を全面に、下にすりガラスの札（店名・日付）
//   frame : オーロラの地に、写真を角丸の1枚として浮かべる（Apple の招待状の形）
//   split : 上6割が写真、下に大きな日付と店名（雑誌の形）
//   night : 写真を暗くして、すみれと緑の光の上にガラスの札（夜6時・9時）
//   bye   : 閉店。写真を白黒にして、最後の日だけ色を残す
// 使い方: node tools/post_img/photo_news.js spec.json   （OUT_DIR か tools/post_img/card-config.js の out に card-<name>.jpg）
// spec = [{name, look, img（ファイルの場所か https）, cr（写真の出どころ）, kind（NEW OPEN 等）, area, title, sub, date, wd, q, tone}]
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const CFG = (() => { try { return require('./card-config.js') } catch (e) { return {} } })();
const OUT = process.env.OUT_DIR || CFG.out || '.';
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const br = s => esc(s).replace(/&lt;br&gt;/g, '<br>');
function src(x) {
  if (/^https?:/.test(x.img)) return x.img;
  const b = fs.readFileSync(x.img), ext = path.extname(x.img).slice(1).replace('jpg', 'jpeg');
  return `data:image/${ext};base64,${b.toString('base64')}`;
}
// 色は HP のオーロラ（琥珀・桃・藤・青緑）から。tone で1本ごとに替える
const TONE = {
  dawn: ['#FFB65C', '#F6A6C8', '#B7A4F2'], mint: ['#2EC4B6', '#B7A4F2', '#F6A6C8'],
  peach: ['#FF8A5B', '#FFB65C', '#F6A6C8'], sky: ['#6FB7F0', '#B7A4F2', '#2EC4B6'], lilac: ['#B7A4F2', '#F6A6C8', '#6FB7F0']
};
function html(x) {
  const T = TONE[x.tone] || TONE.dawn, L = x.look || 'cover', I = src(x);
  const head = `<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&family=Noto+Sans+JP:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>*{box-sizing:border-box;margin:0}html,body{width:540px;height:675px;overflow:hidden}
body{font-family:Inter,"Noto Sans JP",sans-serif;-webkit-font-smoothing:antialiased;color:#1d1d1f;position:relative;background:#F8F8FA}
.ph{position:absolute;background:url("${I}") center/cover no-repeat}
.brand{font:600 11px Inter;letter-spacing:.32em}
.kind{font:600 10.5px Inter;letter-spacing:.28em}
.cr{position:absolute;font:400 8.5px "Noto Sans JP";opacity:.7;letter-spacing:.02em}
.glass{background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.38);backdrop-filter:blur(18px) saturate(1.4);-webkit-backdrop-filter:blur(18px) saturate(1.4);border-radius:22px}
.wglass{background:rgba(255,255,255,.62);border:1px solid rgba(255,255,255,.8);backdrop-filter:blur(22px) saturate(1.5);border-radius:22px;box-shadow:0 18px 40px -18px rgba(40,30,80,.35)}
.aur{position:absolute;inset:0;background:
 radial-gradient(60% 45% at 12% 8%,${T[0]}cc,transparent 70%),
 radial-gradient(55% 45% at 92% 18%,${T[1]}bb,transparent 70%),
 radial-gradient(70% 55% at 60% 100%,${T[2]}aa,transparent 70%),#F8F8FA}
h1{font-family:"Noto Sans JP";font-weight:900;letter-spacing:.005em;line-height:1.22}
.num{font-family:Inter;font-weight:300;letter-spacing:-.04em;line-height:.9}
.q{font:500 13px "Noto Sans JP"}
</style>`;
  const cr = esc(x.cr ? '写真：' + x.cr : '');
  if (L === 'cover') return head + `
<div class="ph" style="inset:0"></div>
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.38) 0,rgba(0,0,0,0) 22%,rgba(0,0,0,0) 45%,rgba(0,0,0,.55) 100%)"></div>
<div style="position:absolute;left:26px;top:24px;right:26px;display:flex;justify-content:space-between;color:#fff"><span class="brand">TOWN NOTE</span><span class="kind">${esc(x.kind)}</span></div>
<div class="glass" style="position:absolute;left:18px;right:18px;bottom:34px;padding:20px 22px 18px;color:#fff">
 <div style="font:500 12.5px 'Noto Sans JP';opacity:.92">${esc(x.area)}</div>
 <h1 style="font-size:${x.hs || 34}px;margin-top:6px">${br(x.title)}</h1>
 <div style="display:flex;align-items:flex-end;justify-content:space-between;margin-top:14px;gap:12px">
  <div class="q" style="opacity:.95;max-width:62%">${esc(x.sub)}</div>
  <div style="text-align:right;white-space:nowrap"><span class="num" style="font-size:52px">${esc(x.date)}</span><span style="font:600 13px 'Noto Sans JP';margin-left:4px">${esc(x.wd)}</span></div>
 </div>
</div>
<div class="cr" style="right:20px;bottom:12px;color:#fff">${cr}</div>`;
  if (L === 'frame') return head + `
<div class="aur"></div>
<div style="position:absolute;left:28px;top:26px;right:28px;display:flex;justify-content:space-between"><span class="brand">TOWN NOTE</span><span class="kind" style="opacity:.7">${esc(x.kind)}</span></div>
<div class="ph" style="left:28px;right:28px;top:64px;height:330px;border-radius:24px;box-shadow:0 30px 60px -28px rgba(60,40,110,.55)"></div>
<div style="position:absolute;left:30px;right:30px;top:412px">
 <div style="display:flex;align-items:baseline;gap:8px"><span class="num" style="font-size:86px">${esc(x.date)}</span><span style="font:700 15px 'Noto Sans JP'">${esc(x.wd)}</span></div>
 <h1 style="font-size:${x.hs || 30}px;margin-top:10px">${br(x.title)}</h1>
 <div style="font:500 13px 'Noto Sans JP';color:#55555c;margin-top:8px">${esc(x.area)}</div>
</div>
<div class="wglass" style="position:absolute;left:22px;right:22px;bottom:20px;padding:11px 16px;border-radius:99px"><span class="q">${esc(x.q)}</span></div>
<div class="cr" style="right:30px;top:398px;color:#55555c">${cr}</div>`;
  if (L === 'split') return head + `
<div class="ph" style="left:0;right:0;top:0;height:450px"></div>
<div style="position:absolute;left:0;right:0;top:0;height:120px;background:linear-gradient(180deg,rgba(0,0,0,.35),transparent)"></div>
<div style="position:absolute;left:26px;top:24px;right:26px;display:flex;justify-content:space-between;color:#fff"><span class="brand">TOWN NOTE</span><span class="kind">${esc(x.kind)}</span></div>
<div class="cr" style="right:16px;top:433px;color:#fff">${cr}</div>
<div style="position:absolute;left:0;right:0;top:450px;bottom:0;background:#fff"></div>
<div style="position:absolute;left:0;right:0;top:450px;height:4px;background:linear-gradient(90deg,${T[0]},${T[1]},${T[2]})"></div>
<div style="position:absolute;left:26px;top:478px;width:170px">
 <div class="num" style="font-size:78px">${esc(x.date)}</div>
 <div style="font:700 14px 'Noto Sans JP';margin-top:6px">${esc(x.wd)}</div>
</div>
<div style="position:absolute;left:210px;right:26px;top:484px;border-left:1px solid #e3e3e8;padding-left:18px">
 <div style="font:500 12px 'Noto Sans JP';color:#6e6e73">${esc(x.area)}</div>
 <h1 style="font-size:${x.hs || 25}px;margin-top:6px">${br(x.title)}</h1>
 <div style="font:500 12.5px 'Noto Sans JP';color:#3a3a3f;margin-top:8px;line-height:1.55">${esc(x.sub)}</div>
</div>
<div style="position:absolute;left:26px;right:26px;bottom:22px;border-top:1px solid #ececf0;padding-top:12px;display:flex;justify-content:space-between"><span class="q">${esc(x.q)}</span><span style="font:600 10px Inter;letter-spacing:.24em;color:#8e8e93">${esc(x.region||'KANSAI')}</span></div>`;
  if (L === 'night') return head + `
<div class="ph" style="inset:0;filter:brightness(.62) saturate(1.1)"></div>
<div style="position:absolute;inset:0;background:radial-gradient(70% 50% at 20% 0%,#B7A4F299,transparent 70%),radial-gradient(60% 45% at 100% 30%,#2EC4B666,transparent 70%),linear-gradient(180deg,rgba(10,14,40,.15),rgba(10,14,40,.75))"></div>
<div style="position:absolute;left:26px;top:24px;right:26px;display:flex;justify-content:space-between;color:#fff"><span class="brand">TOWN NOTE</span><span class="kind">${esc(x.kind)}</span></div>
<div style="position:absolute;left:26px;right:26px;top:150px;color:#fff;text-align:center">
 <div class="num" style="font-size:110px;text-shadow:0 0 40px rgba(183,164,242,.7)">${esc(x.date)}</div>
 <div style="font:600 14px 'Noto Sans JP';letter-spacing:.2em;margin-top:10px">${esc(x.wd)}</div>
</div>
<div class="glass" style="position:absolute;left:22px;right:22px;bottom:34px;padding:20px 22px;color:#fff;text-align:center">
 <div style="font:500 12.5px 'Noto Sans JP';opacity:.9">${esc(x.area)}</div>
 <h1 style="font-size:${x.hs || 30}px;margin-top:6px">${br(x.title)}</h1>
 <div class="q" style="margin-top:10px;opacity:.92">${esc(x.q)}</div>
</div>
<div class="cr" style="right:20px;bottom:12px;color:#fff">${cr}</div>`;
  if (L === 'bye') return head + `
<div class="ph" style="inset:0;filter:grayscale(1) contrast(1.05) brightness(.95)"></div>
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.25) 0,transparent 25%,transparent 40%,rgba(0,0,0,.7) 100%)"></div>
<div style="position:absolute;left:26px;top:24px;right:26px;display:flex;justify-content:space-between;color:#fff"><span class="brand">TOWN NOTE</span><span class="kind">${esc(x.kind || 'LAST DAY')}</span></div>
<div style="position:absolute;left:26px;right:26px;bottom:40px;color:#fff">
 <div style="display:inline-block;background:${T[1]};color:#1d1d1f;font:700 12px 'Noto Sans JP';padding:5px 12px;border-radius:99px">${esc(x.date)}${esc(x.wd)}で閉店</div>
 <h1 style="font-size:${x.hs || 34}px;margin-top:12px">${br(x.title)}</h1>
 <div style="font:500 13px 'Noto Sans JP';opacity:.9;margin-top:8px">${esc(x.area)}</div>
 <div style="height:1px;background:rgba(255,255,255,.35);margin:16px 0 12px"></div>
 <div class="q">${esc(x.q)}</div>
</div>
<div class="cr" style="right:20px;bottom:12px;color:#fff">${cr}</div>`;
  throw new Error('look ' + L);
}
(async () => {
  const specs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch(); let n = 0;
  for (const x of specs) {
    const p = await b.newPage({ viewport: { width: 540, height: 675 }, deviceScaleFactor: 2 });
    await p.setContent(html(x), { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
    // 見出しが札からはみ出す時は字を小さく
    for (let k = 0; k < 6; k++) { const o = await p.evaluate(() => { const h = document.querySelector('h1'); return h.scrollWidth > h.clientWidth + 1 || h.getBoundingClientRect().bottom > 675 }); if (!o) break; await p.evaluate(() => { const h = document.querySelector('h1'); h.style.fontSize = (parseFloat(getComputedStyle(h).fontSize) * .92) + 'px' }) }
    await p.screenshot({ path: path.join(OUT, `card-${x.name}.jpg`), type: 'jpeg', quality: 90 }); n++; await p.close();
  }
  await b.close(); console.log('作った', n, '枚');
})();
