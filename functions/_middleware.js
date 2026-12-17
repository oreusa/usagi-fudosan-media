// 11/15 独自ドメイン townnote.app（オーナーが購入）。townnote.pages.dev に直に来た人は kansai.townnote.app へ引っ越し（301）。
// kansai.townnote.app の入口（akari の gate/ Worker）から取り次がれた分は x-tn-host が付くので、そのまま返す。
async function onRequest0(ctx) {
  const { request } = ctx;
  const url = new URL(request.url);
  // 12/16 Google 対策：Google は前のアドレスを 11/2 から読みに来ておらず、301 に気づいていない。
  // 前のアドレスにだけ「前のアドレスのページ一覧」（/sitemap-old.xml）を置き、Search Console の前のプロパティに送って読み直させる（各ページは 301 で新しい方へ）。
  if (url.hostname === "townnote.pages.dev" && !request.headers.get("x-tn-host") && url.pathname === "/sitemap-old.xml") {
    const sm = await ctx.env.ASSETS.fetch(new Request(new URL("/sitemap-all.xml", url).toString()));
    const body = (await sm.text()).split("https://kansai.townnote.app/").join("https://townnote.pages.dev/");
    return new Response(body, { headers: { "content-type": "application/xml; charset=utf-8", "cache-control": "public, max-age=3600" } });
  }
  if (url.hostname === "townnote.pages.dev" && !request.headers.get("x-tn-host") && (request.method === "GET" || request.method === "HEAD")) {
    return Response.redirect("https://kansai.townnote.app" + url.pathname + url.search, 301);
  }
  // 11/19 owner「全部！」→ 府県・イルミ・紅葉のページも新しい土台（links/shin/*.html）を出す。
  // 今までのページ（links/*.html）は消さずに残している。戻す時はこの SHIN の行を消す。
  const p = url.pathname.replace(/\.html$/, "").replace(/\/$/, "");
  if ((request.method === "GET" || request.method === "HEAD") && (SHIN.has(p) || URU.test(p))) {
    const u = new URL(request.url); u.pathname = "/shin" + p;
    return look(await ctx.env.ASSETS.fetch(new Request(u.toString(), request)));
  }
  // 11/20 owner「月が決めていいよ」→ 街のページ（/machi/<id>）は新しい形（links/shin/machi/<id>.html・tools/shin/machi2.py）。無ければ前のページ
  if ((request.method === "GET" || request.method === "HEAD") && /^\/((machi|jikka)\/[a-z]+-\d+|kaitai(-[a-z]+)?|o\/[0-9a-f]+|kaiten\/\d{8}-[0-9a-f]+|(hatsuuri|nenmatsu|christmas|toshikoshi|hatsumode|kawaru)\/[0-9a-f]{6}|kaimawari)$/.test(p)) {
    const u = new URL(request.url); u.pathname = "/shin" + p;
    const r2 = await ctx.env.ASSETS.fetch(new Request(u.toString(), request));
    if (r2.ok) return look(r2);
  }
  const res = await ctx.next();
  // 11/19 owner「他ページもぜんぶ」→ 新しい土台で作り直していない今までのページに、新しい土台の 頭・下のバー・MENU・文字・夜空 をかぶせる（links/shin/skin.*）。
  // 戻す時はこの if から下の3行を消す（ページの中身は何も変えていない）。
  if (request.method === "GET" && !NOSKIN.has(p) && !URU.test(p) && !/^\/(shin|stats|c|wx|api)(\/|$)/.test(p) && (res.headers.get("content-type") || "").includes("text/html")) {
    return new HTMLRewriter().on("head", { element(e) { e.append(SKIN + LOOK, { html: true }); } }).transform(res);
  }
  return look(res);
}
// 11/20 19:54 owner「月のおすすめで」→ 見た目 D（オーロラとガラス＋箱並べ・links/shin/look.css）を全部のページに。頭で読む＝白い画面が一瞬出ない。
// ?look=0 で前の見た目（その端末で覚える）。戻す時は LOOK を "" にする。
function look(res) {
  if (!(res.headers.get("content-type") || "").includes("text/html")) return res;
  // 12/17 新しい設計 v2 の1件ページ（<html data-v2="1">・tools/shin/v2.py）は look.css を読まない（今の形に重ねない）
  let v2 = false;
  return new HTMLRewriter().on("html", { element(e) { if (e.getAttribute("data-v2")) v2 = true; } })
    .on("head", { element(e) { if (!v2) e.append(LOOK, { html: true }); } }).transform(res);
}
const LOOK = '<script>try{if(localStorage.getItem("tn_ty2")!=="0"&&!/[?&]ty=0/.test(location.search))document.documentElement.classList.add("lk-t1")}catch(e){}try{var v=localStorage.getItem("tn_lk2")||"f",m=location.search.match(/[?&]look=([abcdef0])/);if(m){v=m[1];localStorage.setItem("tn_lk2",v)}if(v!=="0"){var h=document.documentElement;h.classList.add("lk","lk-"+v);if(v==="d"||v==="e"||v==="f")h.classList.add("lk-a","lk-d");if(v==="f")h.classList.add("lk-e")}}catch(e){}</script><link rel="stylesheet" href="/shin/look.css?v=40" id="lkcss"><script src="/shin/look.js?v=37" defer></script>';
const SKIN = '<script>document.documentElement.classList.add("sk");try{if(localStorage.getItem("usagi_theme")==="night")document.documentElement.classList.add("nt")}catch(e){}</script><link rel="stylesheet" href="/shin/skin.css"><script src="/shin/skin.js" defer></script>';
const PF = ["osaka", "kyoto", "hyogo", "nara", "shiga", "wakayama"];
const SHIN = new Set([
  ...PF.map(x => "/odekake-" + x), "/illumination", "/illumination-muryo", ...PF.map(x => "/illumination-" + x),
  "/koyo", ...PF.map(x => "/koyo-" + x),
  "/hatsumode", "/hatsuuri", "/nenmatsu", "/christmas", "/toshikoshi", "/kawaru", "/cake", "/present", "/tomari", "/ima", "/kaiten", "/kaiten-week", "/ranking", "/uru", "/ikura", "/furusato", "/nesage", "/chika-kansai", "/chika-osaka", "/sagasu", "/jikka", "/jikka/shindan", "/akiya-ranking", "/moushikomi", "/koe", "/otoku", "/gyosha", "/gyosha-jikka", "/gyosha-kyoyu", "/gyosha-saikenchiku", "/gyosha-shakuchi", "/gyosha-urenokori",
]);
// 新しい土台のページ（functions/*.js が /shin を出す所）にはかぶせない
// 12/12 売るガイド（大阪・兵庫の家を売る・相続の深いページ・tools/uru_guide）。毎日足すので形で決める
const URU = /^\/uru-[a-z0-9-]+$/;
const NOSKIN = new Set(["", "/odekake", "/okaimono", "/fudosan-list", ...SHIN]);

// 12/6 owner OK「月が問題ないと思うならやって」：アドレスを入口（akari gate Worker）なしで直接この Pages につなぐ準備。
// 入口がしていた4つ（http→https・ads.txt・Search Console の確認ファイル・AdSense の head）を、入口を通らずに来た時だけここでする。
// 入口から来た分（x-tn-host あり）は入口がするので、ここでは何もしない（2重にしない）。
const ADS_PUB = "pub-7967681108376417";
const ADS_TXT = "google.com, " + ADS_PUB + ", DIRECT, f08c47fec0942fa0\n";
const ADS_HEAD = '<meta name="google-adsense-account" content="ca-' + ADS_PUB + '"><script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-' + ADS_PUB + '" crossorigin="anonymous"></script>';
const GVERIFY = ["google89ea47473ae57497.html", "googleb251a60e7b6fcfa1.html"]; // 12/11 2つ目＝Search Console を機械が読むためのアカウントの印
export async function onRequest(ctx) {
  const { request } = ctx;
  if (request.headers.get("x-tn-host")) return onRequest0(ctx);
  const url = new URL(request.url);
  const gh = request.method === "GET" || request.method === "HEAD";
  if (gh && url.protocol === "http:") { url.protocol = "https:"; return Response.redirect(url.toString(), 301); }
  if (url.pathname === "/ads.txt") return new Response(ADS_TXT, { headers: { "content-type": "text/plain; charset=utf-8", "cache-control": "public, max-age=3600" } });
  const gv = url.pathname.match(/^\/(google[0-9a-f]{8,32}\.html)$/);
  if (gv) return GVERIFY.includes(gv[1]) ? new Response("google-site-verification: " + gv[1], { headers: { "content-type": "text/html; charset=utf-8" } }) : new Response("Not Found", { status: 404 });
  // 12/13 Google 対策：Cloudflare が配るたびにできる下書きの写し（<番号>.townnote.pages.dev など）は本物と同じ中身なので、検索に載せない印を付ける（本番の入口 x-tn-host は上で返しているので触らない）
  if (url.hostname.endsWith(".pages.dev") && url.hostname !== "townnote.pages.dev") {
    const r0 = await onRequest0(ctx); const r1 = new Response(r0.body, r0); r1.headers.set("X-Robots-Tag", "noindex, nofollow"); return r1;
  }
  const res = await onRequest0(ctx);
  if (request.method === "GET" && (res.headers.get("content-type") || "").includes("text/html")) {
    return new HTMLRewriter().on("head", { element(e) { e.append(ADS_HEAD, { html: true }); } }).transform(res);
  }
  return res;
}
