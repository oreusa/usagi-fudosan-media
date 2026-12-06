"""12/6 owner「競合調査めちゃくちゃ件数やらせたい」：競合の表の各サイトのトップを開き、外へのリンク（ほかの地域サイト・ポータル）を集めて表に足す。
同じ地域・同じ分野のサイトは互いにリンクし合うことが多い＝1サイトから数件ずつ新しい競合が見つかる。夜の【夜 競合】と合わせて 2,000件へ。
使い方: python3 tools/kyougou/tansaku.py [開くサイト数=200] [足す上限=300]（GitHub Actions kyougou-tansaku.yml・毎日）"""
import re, sys, urllib.request, urllib.parse, html, concurrent.futures as cf
P = "tools/kyougou/list.tsv"
N, MAXADD = int(sys.argv[1]) if len(sys.argv) > 1 else 200, int(sys.argv[2]) if len(sys.argv) > 2 else 300
NG = re.compile(r"(instagram|twitter|x\.com|facebook|tiktok|youtube|youtu\.be|line\.me|google|apple\.com|amazon|rakuten|yahoo|goo\.gl|bit\.ly|wikipedia|"
                r"\.go\.jp|\.lg\.jp|\.ed\.jp|\.ac\.jp|cloudflare|wordpress\.org|w3\.org|adobe|microsoft|github|hatena|ameblo|note\.com|townnote|lifenote|"
                r"doubleclick|googletag|gstatic|jquery|fontawesome|creativecommons|privacy|recaptcha|a8\.net|valuecommerce|accesstrade|afi-b|linksynergy|pinterest|threads\.net)", re.I)
rows = [l.rstrip("\n").split("\t") for l in open(P, encoding="utf-8")]
body = [r for r in rows if r and not r[0].startswith("#") and len(r) >= 4]
have = {urllib.parse.urlsplit(r[3]).netloc.lower().removeprefix("www.") for r in body}
# 前に開いたサイトは後回し（足した元に「探」の付いた物から外へ広げる）
src = [r for r in body if r[3].startswith("http")]
src = sorted(src, key=lambda r: ("探" in (r[4] if len(r) > 4 else ""), r[3]))[:N]
def get(u):
    try:
        q = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (compatible; kyougou-check)"})
        b = urllib.request.urlopen(q, timeout=12).read(600000)
        return b.decode("utf-8", "ignore")
    except Exception:
        return ""
def title(u):
    s = get(u)
    m = re.search(r"<title[^>]*>(.*?)</title>", s, re.S | re.I)
    jp = bool(re.search(r"[ぁ-んァ-ン一-龥]", s[:20000]))
    return (html.unescape(re.sub(r"\s+", " ", m.group(1))).strip()[:40] if m else ""), jp
def links(r):
    s = get(r[3]); own = urllib.parse.urlsplit(r[3]).netloc.lower().removeprefix("www.")
    out = []
    for h in re.findall(r'href="(https?://[^"#]+)"', s):
        d = urllib.parse.urlsplit(h).netloc.lower().removeprefix("www.")
        if not d or d == own or d.endswith("." + own) or own.endswith("." + d) or NG.search(d): continue
        out.append((r[0], r[1], d))
    return out
cand = {}
with cf.ThreadPoolExecutor(16) as ex:
    for res in ex.map(links, src):
        for bun, chi, d in res:
            if d not in have: cand.setdefault(d, [bun, chi, 0]); cand[d][2] += 1
# 2つ以上の競合からリンクされている物を先に（＝その分野でよく知られたサイト）
order = sorted(cand.items(), key=lambda kv: -kv[1][2])[:MAXADD * 2]
add = []
with cf.ThreadPoolExecutor(16) as ex:
    for (d, (bun, chi, n)), (t, jp) in zip(order, ex.map(lambda kv: title("https://" + kv[0] + "/"), order)):
        if not t or not jp or len(add) >= MAXADD: continue
        add.append("\t".join([bun, chi, t.replace("\t", " "), "https://" + d + "/", f"探{n}"]))
if add:
    with open(P, "a", encoding="utf-8") as f: f.write("\n".join(add) + "\n")
print(f"開いた {len(src)}・見つけた {len(cand)}・足した {len(add)}・表 {len(body) + len(add)}件")
