// 12/5 owner「ゴミとか初売りとかどこにあるの・見たことない」→ 作ったのに入口から行けないページを探す。
// トップから、人が押せる（画面に見えている）リンクだけをたどり、何回押せば着くかを数える。サイトマップの全ページと照らし、3回以上か着かない物を出す。
const { chromium } = require('playwright');
const hosts = (process.env.HOSTS || 'kansai.townnote.app kanto.townnote.app').split(' ');
const MAX = 3;
const kata = /^\/(o|kaiten|hatsumode|kawaru|christmas|toshikoshi|nenmatsu|hatsuuri)\/[^/]+$|^\/[a-z]+-\d+(\.html)?$/; // 1件ページは数えない
(async () => {
  const br = await chromium.launch();
  for (const h of hosts) {
    const pg = await br.newPage({ viewport: { width: 390, height: 844 } });
    const depth = new Map([['/', 0]]); let q = ['/'];
    for (let d = 0; d < MAX && q.length; d++) {
      const nq = [];
      for (const p of q) {
        try { await pg.goto('https://' + h + p, { waitUntil: 'networkidle', timeout: 30000 }); } catch (e) { continue; }
        // MENU を開いた時の中身も数える
        try { const m = await pg.$('text=MENU'); if (m) { await m.click({ timeout: 2000 }); await pg.waitForTimeout(400); } } catch (e) {}
        const hs = await pg.$$eval('a[href]', as => as.filter(a => { const r = a.getBoundingClientRect(); const s = getComputedStyle(a); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && !a.closest('.ix,footer .ixl'); }).map(a => a.href));
        for (const u of hs) { let x; try { x = new URL(u); } catch (e) { continue; } if (x.host !== h) continue; let pa = x.pathname.replace(/\.html$/, '').replace(/^\/shin\//, '/'); if (pa === '/index') pa = '/'; if (kata.test(pa)) continue; if (!depth.has(pa)) { depth.set(pa, d + 1); nq.push(pa); } }
      }
      q = nq;
    }
    let sm = '';
    for (const s of ['/sitemap.xml', '/sitemap-main.xml']) { try { sm += await (await fetch('https://' + h + s)).text(); } catch (e) {} }
    const all = [...new Set([...sm.matchAll(/<loc>([^<]+)<\/loc>/g)].map(m => new URL(m[1]).pathname.replace(/\.html$/, '').replace(/^\/shin\//, '/')))].filter(p => !kata.test(p) && !/sitemap/.test(p));
    const far = all.filter(p => !depth.has(p) || depth.get(p) >= 3).sort();
    console.log(`## ${h}  たどれた ${depth.size}・サイトマップ（1件ページ以外）${all.length}・3回以上か着かない ${far.length}`);
    for (const p of far) console.log(`${depth.has(p) ? depth.get(p) + '回' : '着かない'}\t${p}`);
    console.log('# 2回以内に着く: ' + [...depth].filter(([p, d]) => d <= 2).map(([p, d]) => d + ':' + p).join(' '));
  }
  await br.close();
})();
