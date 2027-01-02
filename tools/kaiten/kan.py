"""館ごとの「開店・閉店まとめ」ページ（/kaiten/kan-〇〇）。12/23 月：閉まる店のページが店ごとに分かれ、館でまとめて見られる所が無かった。
行（kansai.json / kaiten.json）と店の中身（shosai）から作るだけで、新しい事実は足さない。動いた店と動く予定が合わせて3店より少ない館は作らない。
関東は scripts/kaiten_kan.py（この写し）。"""
import datetime
import json
import os
import re

W = "月火水木金土日"
KAN = [  # 名前・アドレス・場所の言葉に出る形・公式のお知らせの一覧
    ("ららぽーと堺", "lalaport-sakai", r"ららぽーと堺", "https://mitsui-shopping-park.com/lalaport/sakai/openrenewal/"),
    ("ららぽーと門真", "lalaport-kadoma", r"ららぽーと門真", "https://mitsui-shopping-park.com/lalaport/kadoma/openrenewal/"),
    ("ららぽーとEXPOCITY", "lalaport-expocity", r"ららぽーとEXPOCITY", "https://mitsui-shopping-park.com/lalaport/expocity/openrenewal/"),
    ("ららぽーと和泉", "lalaport-izumi", r"ららぽーと和泉", "https://mitsui-shopping-park.com/lalaport/izumi/openrenewal/"),
    ("天王寺ミオ", "tennoji-mio", r"天王寺ミオ", "https://www.tennoji-mio.co.jp/newshop/renewal_close_list"),
    ("ららぽーと横浜", "lalaport-yokohama", r"ららぽーと横浜", "https://mitsui-shopping-park.com/lalaport/yokohama/openrenewal/"),
    ("ららぽーと湘南平塚", "lalaport-hiratsuka", r"ららぽーと湘南平塚", "https://mitsui-shopping-park.com/lalaport/hiratsuka/openrenewal/"),
    ("ららぽーと柏の葉", "lalaport-kashiwa", r"ららぽーと柏の葉", "https://mitsui-shopping-park.com/lalaport/kashiwa/openrenewal/"),
    ("ららぽーと立川立飛", "lalaport-tachikawa", r"ららぽーと立川立飛", "https://mitsui-shopping-park.com/lalaport/tachikawa/openrenewal/"),
    ("ららぽーと海老名", "lalaport-ebina", r"ららぽーと海老名", "https://mitsui-shopping-park.com/lalaport/ebina/openrenewal/"),
    ("ららぽーとTOKYO-BAY", "lalaport-tokyobay", r"ららぽーとTOKYO-BAY", "https://mitsui-shopping-park.com/lalaport/tokyo-bay/openrenewal/"),
    ("ららぽーと豊洲", "lalaport-toyosu", r"ららぽーと豊洲", "https://mitsui-shopping-park.com/lalaport/toyosu/openrenewal/"),
    ("ららぽーと新三郷", "lalaport-shinmisato", r"ららぽーと新三郷", "https://mitsui-shopping-park.com/lalaport/shinmisato/openrenewal/"),
    ("ららぽーと富士見", "lalaport-fujimi", r"ららぽーと富士見", "https://mitsui-shopping-park.com/lalaport/fujimi/openrenewal/"),
    ("ラゾーナ川崎", "lazona-kawasaki", r"ラゾーナ川崎", "https://mitsui-shopping-park.com/lazona-kawasaki/openrenewal/"),
    ("ららぽーと甲子園", "lalaport-koshien", r"ららぽーと甲子園", "https://mitsui-shopping-park.com/lalaport/koshien/openrenewal/"),
    ("なんばパークス", "namba-parks", r"なんばパークス", "https://nambaparks.com/"),
    ("有明ガーデン", "ariake-garden", r"有明ガーデン", "https://ariake.shopping-sumitomo-rd.com/facility_notice/3066/"),
    ("横浜ベイクォーター", "yokohama-bayquarter", r"横浜ベイクォーター", "https://www.yokohama-bayquarter.com/"),
    ("ノースポート・モール", "northport-mall", r"ノースポート・モール", "https://www.northport.jp/information/"),
    ("ビナウォーク", "vinawalk", r"ビナウォーク", "https://www.odakyu-sc.com/vinawalk/information/"),
    ("ルクア大阪", "lucua-osaka", r"ルクア|LUCUA", "https://www.lucua.jp/topics/", "大阪市北区梅田3-1-3 ルクア大阪"),
    ("イオンレイクタウン", "aeon-laketown", r"イオンレイク|越谷レイクタウン", "https://laketown.aeonmall.jp/news"),
    ("イオンモール多摩平の森", "aeonmall-tamadaira", r"イオンモール多摩平の森", "https://tamadairanomori.aeonmall.jp/news"),
    ("イオンモール大和", "aeonmall-yamato", r"イオンモール大和(?!郡山)", "https://yamato.aeonmall.jp/news"),
    ("イオンモール上尾", "aeonmall-ageo", r"イオンモール上尾", "https://ageo.aeonmall.jp/news"),
    ("イオンモール水戸内原", "aeonmall-mitouchihara", r"イオンモール水戸内原", "https://mitouchihara.aeonmall.jp/news"),
    ("イオンモール幕張新都心", "aeonmall-makuhari", r"イオンモール幕張新都心", "https://makuharishintoshin.aeonmall.jp/news", "千葉市美浜区豊砂1-1 イオンモール幕張新都心"),  # 5つ目＝場所（中の店の番地が別の棟の時だけ書く）
    ("テラスモール松戸", "terracemall-matsudo", r"テラスモール松戸", "https://terracemall.mom/matsudo/event/detail/?cd=001405"),
    ("イオンモール草津", "aeonmall-kusatsu", r"イオンモール草津", "https://kusatsu.aeonmall.jp/news"),
    ("イオンモール神戸南", "aeonmall-kobeminami", r"イオンモール神戸南", "https://kobeminami.aeonmall.jp/news"),
    ("イオンモール大和郡山", "aeonmall-yamatokoriyama", r"イオンモール大和郡山", "https://yamatokoriyama.aeonmall.jp/news"),
]


def _mijika(w, name):
    """まとめの小さい札の文：どの店にも同じに付く館の名前と、すぐ上に出ている閉店の日を外す（12/30 天王寺ミオの17店が同じ文で始まっていた）。"""
    w = re.sub(r"(?:20\d\d年)?\d+月\d+日(?:（[^）]{1,4}）)?で閉店します。?$", "", w)
    w = re.sub(r"[^。]*、$", "", w) if "。" in w and w.endswith("、") and not w.endswith("ですが、") else re.sub(r"ですが、$", "です", w)  # 12/31 「…店ですが、」で文が切れていた
    w = re.sub(r"「[^」]*」が、[^。]*で閉店します。館の公式のお知らせで発表されました。?$", "", w)  # 1/1 店の名前・日付・「館の公式で発表」がどの店にも同じに並んでいた → 「3階にある服の店」だけ残す
    w = re.sub(rf"^{re.escape(name)}(?:の(?=\d+階にある)|にある、?)", "", w)
    if w.rstrip("。") == "専門店": return ""  # 何の店か分からない言葉は出さない
    return re.sub(rf"^[^。、]{{0,20}}?{re.escape(name)}の(?=[^。]*。?$)", "", w).split("。")[0]  # 1/2 札の中に3文まで入って縦に長かった → 最初の1文だけ


def _ido(x): return "館内で移転" in (x.get("pt") or "") or "階へ移動" in x["n"]


def _d(x): return datetime.date.fromisoformat(x["d"])


def rows_of(k, items, today):
    """その館の、これから動く店と、この45日に動いた店と、120日までに開いた店（期間限定と閉まった店は45日まで。1店のページが120日で終わるのに合わせる）"""
    return [x for x in items if re.search(k[2], (x.get("pl") or "") + " " + x["n"]) and (_d(x) - today).days >= (-120 if x["k"] == "open" else -45)]


def kans(items, today):
    out = []
    for k in KAN:
        r = rows_of(k, items, today)
        kore = sum(1 for x in r if _d(x) >= today); chika = sum(1 for x in r if (_d(x) - today).days >= -45)
        if chika >= 3 or (kore and len(r) >= 10): out.append((k, r))  # 12/27 4店→3店：1店の45日が過ぎただけで、出ていたページが急に消えた
    return out


def way_of(rows, shosai, esc):
    """駅からの行き方と駐車場。公式で確かめて1店のページに書いた物を、館のページにも出す"""
    walk = park = ""
    for x in rows:
        s = shosai(x["n"], x["d"], x)
        walk = walk or next((a for q, a in s.get("qa") or [] if q.startswith("駅から")), "")
        park = park or next((a for q, a in s.get("qa") or [] if q.startswith("駐車場")), "") or s.get("park", "")
    return [(t, esc(v)) for t, v in (("駅から", walk), ("駐車場", park)) if v]


def link_of(x, items, today):
    """1店のページから館のまとめへの1行（館のページがある時だけ）"""
    for k, r in kans(items, today):
        if any(y is x for y in r): return f'<p class="sp-more"><a href="/kaiten/kan-{k[1]}" data-k="1店｜館のまとめ">{k[0]}の開店・閉店をまとめて見る →</a></p>'
    return ""


def pages(items, today, spd, slug, shosai, esc, base, afi):
    made = []
    for k, r in kans(items, today):
        name = k[0]
        src = next((os.path.join(spd, slug(x) + ".html") for x in r if os.path.exists(os.path.join(spd, slug(x) + ".html"))), None)
        if not src: continue
        t = open(src, encoding="utf-8").read()
        if '<nav class="sp-bc"' not in t or '<div class="kfol">' not in t: continue
        up = sorted((x for x in r if _d(x) >= today), key=lambda x: (x["d"], x["n"]))
        ido = [x for x in up if x["k"] == "close" and _ido(x)]  # 館の中で場所が変わるだけの店は「閉まる店」の数に入れない
        cl = [x for x in up if x["k"] == "close" and x not in ido]; op = [x for x in up if x["k"] != "close"]
        dn = sorted((x for x in r if _d(x) < today), key=lambda x: x["d"], reverse=True)
        nx = next((x for x in up if not x.get("fuzzy")), (up or dn)[0]); nd = _d(nx)  # 1/1 これから動く店が0になっても、45日は「動いた店」のまとめとして残す（検索に載った後に消えない）
        da = [x for x in dn if (today - _d(x)).days <= 45]; dc = sum(1 for x in da if x["k"] == "close" and not _ido(x)); di = sum(1 for x in da if _ido(x)); do = len(da) - dc - di
        pls = [x.get("pl") or "" for x in r]
        ad = (k[4] if len(k) > 4 else "") or next((x["pl"] for x in r if re.search(r"\d", x.get("pl") or "") and x.get("n0")), "") or next((p for p in pls if re.search(r"市.*\d+-\d|[町山]\d", p)), "") or next((p for p in pls if name in p), pls[0])
        ad = m.group(1) + " " + name if (m := re.fullmatch(re.escape(name) + r"（([^（）]*\d[^（）]*)）", ad)) else re.sub(r"（[^（）]*）$", "", ad)  # 1/1 「越谷市」だけ・館の名前だけになる館があった
        ad = ad[:ad.find(name) + len(name)] if name in ad else ad  # 12/30 「天王寺ミオ BOX cafe&space 天王寺ミオ店」のように、中の店の名前まで場所に出ていた

        def li(x):
            s = shosai(x["n"], x["d"], x); d = _d(x)
            w = x.get("fuzzy") or f"{d.month}/{d.day}（{W[d.weekday()]}）"
            v = ("館内で移転" if _ido(x) else "閉店") if x["k"] == "close" else (x.get("sub") or "") + ("期間限定" if x["k"] == "pop" else "オープン")
            bits = [f"{w} {v}", s.get("kai", ""), _mijika(s.get("what") or "", name) or s.get("atsukai", ""), "" if x["k"] != "close" or not s.get("sale") else s["sale"] if "している" in s["sale"] else "閉店セール：" + s["sale"]]
            nm = x.get("n0") or x["n"]
            u = f'/kaiten/{slug(x)}' if os.path.exists(os.path.join(spd, slug(x) + ".html")) else x["u"]
            return f'<a href="{esc(u)}" data-k="館のまとめ｜店">{esc(nm)}<small>{esc("・".join(b for b in bits if b))}</small></a>'

        def sec(h, p, xs):
            return f'<section class="sp-sec"><h2>{esc(h)}</h2><p class="sp-chk">{esc(p)}</p><div class="drel">' + "".join(li(x) for x in xs) + "</div></section>" if xs else ""
        kau = list(dict.fromkeys(b for x in cl if (b := afi(x))))[:6]  # 12/31 投稿の行き先はこのまとめなのに、買える物が0だった
        kau = ('<section class="sp-sec sp-buy"><h2>閉まる店の品を、通販でさがす</h2><p class="sp-chk">店が閉まった後も、関連の品を楽天で探せます（店頭と同じ品とは限りません。広告のリンクです。紹介料をいただくことがあります）。</p>'
               + "".join(f'<p class="sp-more"><a href="{esc(u)}" target="_blank" rel="nofollow noopener sponsored" data-k="館のまとめ｜通販 楽天（閉店）">{esc(b)} →</a></p>' for b, u in kau) + "</section>") if kau else ""
        sale = [x for x in cl if shosai(x["n"], x["d"], x).get("sale")]
        lead = f"{name}で、これから" + "、".join(([f"{len(cl)}店が閉まり"] if cl else []) + ([f"{len(op)}店が開き"] if op else [])) + "ます。" + (f"閉店セールをしている店は{len(sale)}店。" if sale else "") + "館の公式のお知らせを1件ずつ見て、日付と階を書いています。"
        if not up: lead = f"{name}で、この45日に" + "、".join(([f"{dc}店が閉まり"] if dc else []) + ([f"{do}店が開き"] if do else []) + ([f"{di}店が館の中で移り"] if di else [])) + "ました。これから開く店・閉まる店は、いま発表されている物がありません。"
        ver = ("閉店" if nx["k"] == "close" else "オープン") + ("" if up else "しました")
        if _ido(nx): ver = "館内で移転" + ("" if up else "しました")
        _sn = nx.get("n0") or nx["n"]; _sn = re.sub(r"[ 　]*" + re.escape(name) + "店?$", "", _sn) or _sn  # 1/2 題に館の名前があるのに店名にも付き、スマホで「閉店」だけ次の行に落ちていた
        when = f'<div class="sp-when" data-d="{nx["d"]}" data-k="{nx["k"]}"><b>{nd.month}/{nd.day}<small>（{W[nd.weekday()]}）{esc(_sn)} {ver}</small></b><span class="cd" id="cd"></span></div>'
        dl = [("場所", esc(ad))] + ([("これから閉まる店", f"{len(cl)}店（{_d(cl[0]).month}/{_d(cl[0]).day}{"" if cl[0]["d"] == cl[-1]["d"] else f"〜{_d(cl[-1]).month}/{_d(cl[-1]).day}"}）")] if cl else []) + ([("これから開く店", f"{len(op)}店")] if op else []) + \
             way_of(r, shosai, esc) + \
             [("元の発表", f'<a href="{k[3]}" target="_blank" rel="noopener" data-k="館のまとめ｜公式">{esc(name)}の公式のお知らせ ↗</a>')]
        g = re.search(r'<div class="sp-hero">.*?<h1>', t, re.S).group(0)
        g = re.sub(r'<span class="tag [a-z]+">.*?</span>', '<span class="tag open">まとめ</span>', g); g = re.sub(r'(<span class="gn">.*?</svg>)[^<]*', r'\1施設', g, flags=re.S); g = re.sub(r'<span class="hs">.*?</span>', "", g)
        bc = re.sub(r'› [^›<]*</nav>$', f'› {esc(name)}</nav>', re.search(r'<nav class="sp-bc".*?</nav>', t, re.S).group(0), flags=re.S)
        h1 = f"{name}の開店・閉店"
        body = (bc + g + esc(h1) + "</h1></div></div>" + when + f'<p class="sp-pt">{esc(lead)}</p><dl class="sp-dl">' + "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in dl) + "</dl>"
                f'<div class="sp-btn"><a class="p" href="{k[3]}" target="_blank" rel="noopener" data-k="館のまとめ｜公式ボタン">公式のお知らせを見る ↗</a><button type="button" class="s" id="sh" data-k="館のまとめ｜送る">LINEなどで送る</button></div>'
                + sec(f"{name}でこれから閉まる店", "店の名前を押すと、閉店後の問い合わせ先など、くわしいページが開きます。", cl + ido)
                + kau
                + sec(f"{name}でこれから開く店", "期間限定の店と、館の中で移る店も入れています。", op)
                + sec("この45日に開いた店・閉まった店", "新しい順です。", [x for x in dn if (today - _d(x)).days <= 45])
                + sec(f"その前に{name}にできた新しい店", "開いてから4か月までの店です。", [x for x in dn if (today - _d(x)).days > 45]))
        a = t.index('<nav class="sp-bc"'); b = t.index('<div class="kfol">')
        t = t[:a] + body + t[b:]
        yr = sorted({_d(x).year for x in up}); title = f"{name}の閉店・開店 {yr[-1]}｜これから閉まる{len(cl)}店" + (f"・開く{len(op)}店" if op else "") + "の日付と階" if cl else f"{name}の新しいお店 {yr[-1]}｜これから開く{len(op)}店" if op else f"{name}の閉店・開店 {today.year}｜この45日に動いた{len(da)}店の日付と階"
        names = "・".join((x.get("n0") or x["n"]) for x in (cl or op or da)[:4])
        desc = f"{lead}{names}ほか。{today.month}/{today.day}に確かめました。"
        url = f"{base}kaiten/kan-{k[1]}"; old = re.search(r'<link rel="canonical" href="([^"]+)"', t); old = old.group(1) if old else ""
        t = re.sub(r"<title>.*?</title>", f"<title>{esc(title)}</title>", t, count=1, flags=re.S)
        for prop in ('<meta name="description" content="', '<meta property="og:description" content="'):
            t = re.sub("(" + re.escape(prop) + ')[^"]*', lambda m: m.group(1) + esc(desc), t, count=1)
        t = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + esc(h1), t, count=1)
        if old: t = t.replace(f'"{old}"', f'"{url}"')
        t = re.sub(r'<script type="application/ld\+json">.*?</script>', "", t, flags=re.S).replace('<meta name="robots" content="noindex,follow">', "")
        ld = {"@context": "https://schema.org", "@type": "ItemList", "name": h1, "numberOfItems": len(up), "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": x["n"], "url": f"{base}kaiten/{slug(x)}"} for i, x in enumerate(up)]}
        t = t.replace("</head>", f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head>', 1)
        open(os.path.join(spd, f"kan-{k[1]}.html"), "w", encoding="utf-8").write(t)
        made.append(f"kan-{k[1]}")
    return made
