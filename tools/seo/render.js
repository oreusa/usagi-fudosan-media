// 12/4 検索の表示が 11/22 から ほぼ0。Google はページの JS を動かしてから中身を読む。
// 本番のページを Googlebot（スマホ）の名乗りで開き、JS のあとに 題・robots・canonical・行き先・見える字の数 が変わっていないかを出す。
const { chromium } = require('playwright');
const UA = 'Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)';
const U = process.argv.slice(2);
(async () => {
  const b = await chromium.launch();
  for (const u of U) {
    const c = await b.newContext({ userAgent: UA, viewport: { width: 412, height: 900 } });
    const p = await c.newPage(); const errs = [];
    p.on('pageerror', e => errs.push(String(e).slice(0, 120)));
    let st = 0;
    try { const r = await p.goto(u, { waitUntil: 'networkidle', timeout: 45000 }); st = r && r.status(); } catch (e) { console.log(u, 'ひらけない', String(e).slice(0, 100)); continue; }
    await p.waitForTimeout(2000);
    const raw = await (await c.request.get(u)).text();
    const rawT = raw.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').length;
    const d = await p.evaluate(() => ({
      url: location.href, title: document.title,
      robots: [...document.querySelectorAll('meta[name=robots],meta[name=googlebot]')].map(m => m.content).join(','),
      can: [...document.querySelectorAll('link[rel=canonical]')].map(l => l.href).join(','),
      h1: [...document.querySelectorAll('h1')].map(h => h.innerText.trim().slice(0, 40)).join(' / '),
      vis: document.body.innerText.replace(/\s+/g, ' ').length,
      dom: document.body.textContent.replace(/\s+/g, ' ').length,
      hiddenBody: getComputedStyle(document.body).display === 'none' || getComputedStyle(document.body).visibility === 'hidden',
    }));
    console.log(['==', u, 'status', st, '| 元のHTMLの字', rawT, '| JSのあと 見える字', d.vis, '/ 全部の字', d.dom].join(' '));
    console.log('   行き先', d.url === u ? '同じ' : d.url, '| 題', d.title.slice(0, 50), '| robots', d.robots || 'なし', '| canonical', d.can || 'なし', '| h1', d.h1 || 'なし', d.hiddenBody ? '| !! 本文が隠れている' : '', errs.length ? '| JSの失敗 ' + errs.join(' ; ') : '');
    await c.close();
  }
  await b.close();
})();
