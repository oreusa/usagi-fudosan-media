#!/usr/bin/env python3
"""しらべ 機械の段（12/7）。
地域サイト（sites.txt）の robots.txt → サイトマップ と RSS だけを読み、
ページのURL・題（RSSにある時）・更新日を1行ずつ集める。ページ本体は開かない（相手の負担を小さく）。
1サイト最大 MAXP 行・サイトマップは最大 MAXS 枚・1サイトの間は0.3秒あける。うちのHPは開かない。
出力: out/rows.csv（14列 しらべの表と同じ）・out/sections.csv（サイトごとの節＝URLの1段目の数）
"""
import csv, gzip, io, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET

MAXP, MAXS, UA = 500, 12, "Mozilla/5.0 (compatible; townnote-research/1.0)"
OWN = ("townnote", "lifenote")
today = time.strftime("%Y-%m-%d")


def get(url, n=4_000_000):
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=20)
        b = r.read(n)
        if url.endswith(".gz") or b[:2] == b"\x1f\x8b":
            b = gzip.decompress(b)
        return b
    except Exception:
        return b""


def locs(xml):
    out = []
    try:
        root = ET.fromstring(xml)
    except Exception:
        return [], []
    sm, pg = [], []
    for el in root.iter():
        t = el.tag.split("}")[-1]
        if t in ("sitemap", "url"):
            loc = lm = ""
            for c in el:
                ct = c.tag.split("}")[-1]
                if ct == "loc": loc = (c.text or "").strip()
                if ct == "lastmod": lm = (c.text or "").strip()[:10]
            if loc: (sm if t == "sitemap" else pg).append((loc, lm))
    return sm, pg


def rss(xml):
    out = []
    try:
        root = ET.fromstring(xml)
    except Exception:
        return out
    for el in root.iter():
        t = el.tag.split("}")[-1]
        if t in ("item", "entry"):
            ti = li = dt = ""
            for c in el:
                ct = c.tag.split("}")[-1]
                if ct == "title": ti = (c.text or "").strip()
                if ct == "link": li = (c.text or c.get("href") or "").strip()
                if ct in ("pubDate", "updated", "published", "date"): dt = (c.text or "").strip()
            if li: out.append((li, ti, dt))
    return out


def site(host):
    if any(o in host for o in OWN): return host, [], "うちのHP"
    base = "https://" + host
    rob = get(base + "/robots.txt", 200_000).decode("utf-8", "ignore")
    sms = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", rob) or [base + "/sitemap.xml", base + "/sitemap_index.xml"]
    rows, seen, n = [], set(), 0
    q = list(dict.fromkeys(sms))
    while q and n < MAXS and len(rows) < MAXP:
        u = q.pop(0); n += 1; time.sleep(0.3)
        sm, pg = locs(get(u))
        q += [s for s, _ in sm if s not in q]
        for loc, lm in pg:
            if loc not in seen and len(rows) < MAXP:
                seen.add(loc); rows.append((loc, "", lm, "サイトマップ"))
    for f in ("/feed", "/rss", "/rss.xml", "/feed.xml", "/index.xml", "/atom.xml"):
        time.sleep(0.3)
        for li, ti, dt in rss(get(base + f, 2_000_000)):
            if li not in seen:
                seen.add(li); rows.append((li, ti[:30], dt[:16], "RSS"))
        if any(r[3] == "RSS" for r in rows): break
    return host, rows, "" if rows else "サイトマップもRSSも無い"


def sec(u):
    p = urllib.parse.urlparse(u).path.strip("/").split("/")
    return p[0] if p and p[0] else "(top)"


def main(sites_file, outdir, part, parts):
    hosts = [h.strip() for h in open(sites_file) if h.strip()]
    hosts = [h for i, h in enumerate(hosts) if i % parts == part]
    with ThreadPoolExecutor(12) as ex:
        res = list(ex.map(site, hosts))
    with open(f"{outdir}/rows-{part}.csv", "w", newline="", encoding="utf-8") as f, \
         open(f"{outdir}/sections-{part}.csv", "w", newline="", encoding="utf-8") as g:
        w, s = csv.writer(f), csv.writer(g)
        for host, rows, why in res:
            cnt = {}
            for loc, ti, lm, kind in rows:
                w.writerow(["", "機械", kind, "", "HP", host, loc, ti, "1ページ", "", lm, "", "", today])
                cnt[sec(loc)] = cnt.get(sec(loc), 0) + 1
            for k, v in sorted(cnt.items(), key=lambda x: -x[1])[:40]:
                s.writerow([host, k, v])
            if why: s.writerow([host, "（" + why + "）", 0])
    print(part, sum(len(r) for _, r, _ in res), "行", sum(1 for _, r, _ in res if r), "/", len(hosts), "サイト")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
