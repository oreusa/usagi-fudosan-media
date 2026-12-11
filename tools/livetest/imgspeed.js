// 12/10 owner「HPの画像の読み込み遅い・スクロールしてから読み込んでる？」→ 本番で画像1枚ずつの時間を測る
// node tools/livetest/imgspeed.js <出力dir> <URL...>
// iPhone（4G相当：下り9Mbps・往復150ms）で開き、①最初の画面の画像がいつ出たか ②下へ流した時、画面に入ってから画像が出るまで何ms白いままか
// ③画像の大きさ（バイト・表示の幅と元の幅）④ Cloudflare のキャッシュ（cf-cache-status・age）を出す。
const { chromium, devices } = require('playwright');
const fs = require('fs');
(async () => {
  const [out, ...urls] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const md = ['# 画像の速さ（iPhone・4G相当）', ''];
  for (const url of urls) {
    for (const warm of [0, 1]) {
      const ctx = await b.newContext({ ...devices['iPhone 13'] });
      const p = await ctx.newPage();
      const cdp = await ctx.newCDPSession(p);
      await cdp.send('Network.enable');
      await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 9e6 / 8, uploadThroughput: 3e6 / 8 });
      const res = {};
      p.on('response', async r => {
        if (r.request().resourceType() !== 'image') return;
        const h = r.headers();
        res[r.url()] = { st: r.status(), cache: h['cf-cache-status'] || '', age: h['age'] || '', cc: h['cache-control'] || '', len: +(h['content-length'] || 0), via: h['server'] || '' };
      });
      if (warm) { await p.goto(url, { waitUntil: 'load', timeout: 60000 }).catch(() => {}); await p.waitForTimeout(1500); }
      const t0 = Date.now();
      await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 }).catch(() => {});
      // 画面に入った時刻と、画像が出た（読み込み終わり＋ld/on）時刻を、ページの中で記録する
      await p.evaluate(() => {
        window.__iv = {}; window.__ok = {};
        const T = () => performance.now();
        const seen = new WeakSet();
        const io = new IntersectionObserver(es => es.forEach(e => { const s = e.target.currentSrc || e.target.src; if (e.isIntersecting && !(s in __iv)) __iv[s] = T(); }));
        const scan = () => document.querySelectorAll('img').forEach(im => {
          if (seen.has(im)) return; seen.add(im); io.observe(im);
          const done = () => { const s = im.currentSrc || im.src; if (!(s in __ok)) __ok[s] = T(); };
          if (im.complete && im.naturalWidth) done(); else im.addEventListener('load', done);
        });
        scan(); new MutationObserver(scan).observe(document.documentElement, { childList: true, subtree: true });
      });
      await p.waitForTimeout(4000);
      const H = await p.evaluate(() => innerHeight);
      for (let y = 0; y < 12; y++) { await p.mouse.wheel(0, H * 0.8); await p.waitForTimeout(700); }
      await p.waitForTimeout(2500);
      const d = await p.evaluate(() => {
        const nav = performance.getEntriesByType('navigation')[0];
        const rs = {}; performance.getEntriesByType('resource').forEach(r => { if (r.initiatorType === 'img' || /\.(webp|jpe?g|png|avif)/.test(r.name)) rs[r.name] = { start: r.startTime, end: r.responseEnd, size: r.transferSize, ttfb: r.responseStart - r.requestStart }; });
        const ims = [...document.querySelectorAll('img')].map(im => ({ src: im.currentSrc || im.src, lazy: im.loading, w: im.clientWidth, nw: im.naturalWidth, op: getComputedStyle(im).opacity }));
        return { dcl: nav && nav.domContentLoadedEventEnd, iv: __iv, ok: __ok, rs, ims };
      });
      const rows = d.ims.filter(x => x.src && d.iv[x.src] != null).map(x => {
        const r = d.rs[x.src] || {}, h = res[x.src] || {};
        const blank = d.ok[x.src] != null ? Math.max(0, d.ok[x.src] - d.iv[x.src]) : null;
        return { src: x.src.replace(/^https?:\/\/[^/]+/, ''), seen: Math.round(d.iv[x.src]), shown: d.ok[x.src] != null ? Math.round(d.ok[x.src]) : null, blank: blank == null ? null : Math.round(blank), start: Math.round(r.start || 0), ttfb: Math.round(r.ttfb || 0), kb: Math.round((r.size || h.len || 0) / 1024), w: x.w, nw: x.nw, lazy: x.lazy, cache: h.cache, age: h.age, cc: h.cc };
      });
      rows.sort((a, b) => a.seen - b.seen);
      const bl = rows.map(r => r.blank).filter(v => v != null).sort((a, b) => a - b);
      const med = bl.length ? bl[Math.floor(bl.length / 2)] : 0, worst = bl.length ? bl[bl.length - 1] : 0;
      const first = rows.filter(r => r.seen < 300);
      const kb = rows.reduce((s, r) => s + r.kb, 0);
      const over = rows.filter(r => r.nw && r.w && r.nw > r.w * 3.2).length;
      const miss = rows.filter(r => r.cache && r.cache !== 'HIT').length;
      md.push(`## ${url}（${warm ? '2回目に開いた時' : '初めて開いた時'}）`, '',
        `- 見えた画像 ${rows.length}枚・合計 ${kb}KB・最初の画面 ${first.length}枚（全部出たのは ${first.length ? Math.max(...first.map(r => r.shown || 0)) : 0}ms）`,
        `- 画面に入ってから出るまで：真ん中 ${med}ms・一番遅い ${worst}ms・1秒より遅い ${bl.filter(v => v > 1000).length}枚・出なかった ${rows.filter(r => r.shown == null).length}枚`,
        `- 表示の幅の3倍より大きい元の絵 ${over}枚・Cloudflare のキャッシュに無かった ${miss}枚・往復の待ち(TTFB)の真ん中 ${(rows.map(r => r.ttfb).sort((a, b) => a - b)[Math.floor(rows.length / 2)]) || 0}ms`, '',
        '| 画面に入った | 出た | 白い間 | 取り始め | TTFB | KB | 表示幅/元幅 | lazy | cache | age | src |', '|--:|--:|--:|--:|--:|--:|--|--|--|--|--|',
        ...rows.slice(0, 40).map(r => `| ${r.seen} | ${r.shown ?? '×'} | ${r.blank ?? '×'} | ${r.start} | ${r.ttfb} | ${r.kb} | ${r.w}/${r.nw} | ${r.lazy} | ${r.cache} | ${r.age} | ${r.src.slice(0, 60)} |`), '');
      fs.writeFileSync(`${out}/img-${urls.indexOf(url)}-${warm}.json`, JSON.stringify({ url, warm, rows }, null, 1));
      await ctx.close();
    }
  }
  fs.writeFileSync(`${out}/latest.md`, md.join('\n') + '\n');
  console.log(md.slice(0, 80).join('\n'));
  await b.close();
})();
