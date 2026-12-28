"""11/18 オーナー「しっかり仕組みの確認と改善」「そんなミスダメだろ」
関東の公開（akari page.yml）が点検で止まったのに、1時間以上だれも気づかなかった（11/17 にも関東の /kaitai が3日止まっていた）。
→ 公開・毎日の機械が「最後に失敗した」「決めた時間より長く成功していない」を1回で全部見る。
見回り（13:47・18:47・23:47）と朝の回の最初に回す。× が1つでもあれば、その回のうちに直す。

使い方: python3 tools/allcheck/kikai.py   （gh が使える所。Actions では GH_TOKEN を渡す）
× の時は終わりの値が 1。"""
import datetime as dt
import json
import subprocess
import sys

# (リポジトリ, 機械, 何をするか, 成功が空いてよい時間)  ※ GitHub の時刻起動は3〜4時間遅れるので、毎日の物は30時間
KIKAI = [
    ("oreusa/akari-auto", "page.yml", "関東HPを作って公開（1日2回）", 16),
    ("oreusa/akari-auto", "linkcheck.yml", "関東のリンク点検", 30),
    ("oreusa/akari-auto", "ranking.yml", "関東ランキング", 30),
    ("oreusa/akari-auto", "metrics.yml", "関東の数字", 30),
    ("oreusa/usagi-fudosan-media", "link-stats.yml", "関西HPの毎日の作り直し・数字", 30),
    ("oreusa/usagi-fudosan-media", "kaiten-collect.yml", "開店・閉店ニュース集め（6時間ごと）", 10),
    # 11/18 GitHub の30分おきの起動は数時間抜けることがある（11/17 は9時間空いた）。予約は前もって入るので12時間
    ("oreusa/usagi-fudosan-media", "book.yml", "X・Threads の予約", 12),
    ("oreusa/usagi-fudosan-media", "allcheck.yml", "全ページ点検", 30),
    ("oreusa/usagi-fudosan-media", "formcheck.yml", "申し込みの送信テスト", 16),
    ("oreusa/usagi-fudosan-media", "headcheck.yml", "ページの頭の点検", 30),
    ("oreusa/usagi-fudosan-media", "indexnow.yml", "Bing へ送る", 30),
    ("oreusa/usagi-fudosan-media", "post-img.yml", "投稿の絵", 30),
    ("oreusa/usagi-fudosan-media", "metrics.yml", "関西の数字", 16),
    # 関西は点検が公開を止めない（赤になるだけ）。赤のまま出ている＝お客さんに見えている
    # 11/25 オーナー「全部は全部だよ」：関西と関東の違い（ページの種類・中身・無いアドレス・投稿の予定・動画）。赤＝違いがある＝その回に直す（stats/ryouhou.md）
    ("oreusa/usagi-fudosan-media", "ryouhou.yml", "関西と関東の違い（stats/ryouhou.md）", 99999),
    ("oreusa/usagi-fudosan-media", "ngcheck.yml", "関西のページの見せてはいけない言葉", 99999),
]


# 11/26 オーナー「ちゃんと全部仕組みづくり」：上の表に載せ忘れた機械は見られていなかった（ig-post-reel・townnotes-geo）。
# 時刻で動く機械（cron のある .github/workflows）を両方のリポジトリから自分で探し、表に無い物も30時間で見る。
def _kakure():
    import os, re
    base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    have = {(r, w) for r, w, _, _ in KIKAI}
    out = []
    for repo in ("oreusa/usagi-fudosan-media", "oreusa/akari-auto"):
        d = os.path.join(base, repo.split("/")[1], ".github", "workflows")
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if f.endswith((".yml", ".yaml")) and (repo, f) not in have:
                if re.search(r"^\s*-\s*cron:", open(os.path.join(d, f), encoding="utf-8").read(), re.M):
                    out.append((repo, f, f"表に無い時刻の機械 {f}", 30))
    return out


KIKAI += _kakure()

def gh(path):
    out = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip()[:200])
    return json.loads(out.stdout)


def t(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


now = dt.datetime.now(dt.timezone.utc)
bad = []
rows = []
# 11/26 オーナー「仕組みが良くてパフォーマンス落ちるのはダメ」：1つずつ聞くと45秒かかった→同時に聞く（30秒以内の決まり）
from concurrent.futures import ThreadPoolExecutor


def _runs(item):
    repo, wf = item[0], item[1]
    try:
        return gh(f"repos/{repo}/actions/workflows/{wf}/runs?per_page=15&exclude_pull_requests=true")["workflow_runs"], None
    except Exception as e:
        return None, e


with ThreadPoolExecutor(8) as _ex:
    _got = list(_ex.map(_runs, KIKAI))
for (repo, wf, what, hours), (runs, err) in zip(KIKAI, _got):
    if err is not None:  # 読めない＝見えていない、も × にする
        bad.append(f"× {what}（{repo.split('/')[1]} {wf}）：読めない {err}")
        continue
    runs = [r for r in runs if r.get("head_branch") in ("main", None) or r.get("event") in ("schedule", "workflow_dispatch")]
    done = [r for r in runs if r["status"] == "completed" and r["conclusion"] not in ("cancelled", "skipped")]
    ok = [r for r in done if r["conclusion"] == "success"]
    last = done[0] if done else None
    age = (now - t(ok[0]["updated_at"])).total_seconds() / 3600 if ok else None
    mark = "○"
    why = ""
    if last and last["conclusion"] != "success":
        mark, why = "×", f"最後の回が {last['conclusion']}（{t(last['updated_at']).astimezone(dt.timezone(dt.timedelta(hours=9))):%m/%d %H:%M}）{last['html_url']}"
    elif age is None or age > hours:
        mark, why = "×", f"{hours}時間より長く成功していない（最後の成功 {'なし' if age is None else f'{age:.0f}時間前'}）"
    line = f"{mark} {what}（{repo.split('/')[1]} {wf}）" + (f"：{why}" if why else f"：最後の成功 {age:.0f}時間前")
    rows.append(line)
    if mark == "×":
        bad.append(line)

# 関西HPの公開（Cloudflare Pages）：main の最新の印が success か
try:
    sha = gh("repos/oreusa/usagi-fudosan-media/commits/main")["sha"]
    cr = gh(f"repos/oreusa/usagi-fudosan-media/commits/{sha}/check-runs")["check_runs"]
    cf = [c for c in cr if c["name"] == "Cloudflare Pages"]
    if cf and cf[0]["status"] == "completed" and cf[0]["conclusion"] != "success":
        bad.append(f"× 関西HPの公開（Cloudflare Pages）：main {sha[:7]} が {cf[0]['conclusion']}")
    else:
        rows.append(f"○ 関西HPの公開（Cloudflare Pages）：main {sha[:7]} {cf[0]['status'] if cf else '印なし'}")
except Exception as e:
    bad.append(f"× 関西HPの公開：読めない {e}")

# 11/20：formcheck.yml は「動いた」だけで○になり、中身の「申し込みが送れない」を15時間見逃した（11/19 18時〜）。結果の中身も見る。
try:
    import json, os
    fc = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "stats", "formcheck.json"), encoding="utf-8"))
    for k, s in fc.get("sites", {}).items():
        ng = [r["name"] + "：" + r.get("why", "") for r in s.get("rows", []) if not r.get("ok")]
        if ng:
            bad.append(f"× 申し込みが最後まで送れない（{k}・{fc.get('at')}）：" + "／".join(ng))
        else:
            rows.append(f"○ 申し込みの通し（{k}・{fc.get('at')}）")
except Exception as e:
    bad.append(f"× 申し込みの通し：stats/formcheck.json が読めない {e}")

# 11/26 オーナー「bufferとかその他ツールにも使用制限あるんじゃなかった？」「管理する担当も」：
# GitHub Pages は公開するサイトが1GBまで。関西は出し終わったリール動画で約2GBになっていた（#1260 で消した）。
# main の中身の大きさを数え、900MB を越えたら ×（media/reels の古い mp4 を消す。HP からの参照は無い）。
import os as _os
for _repo, _dir in (("oreusa/usagi-fudosan-media", "usagi-fudosan-media"), ("oreusa/akari-auto", "akari-auto")):
    _path = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))), _dir)
    # 12/4 夜：月の手元は /tmp/usagi・/tmp/akari なので「数えられない」のまま流れていた → あるリポを使う
    if not _os.path.isdir(_path):
        _path = next((q for q in (_os.path.join("/tmp", "usagi" if "usagi" in _dir else "akari"), _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))) if _os.path.isdir(_os.path.join(q, ".git")) and (_dir.split("-")[0] in q or q.endswith(_dir))), _path)
    try:
        subprocess.run(["git", "-C", _path, "fetch", "-q", "origin", "main"], timeout=120, check=True)
        # 12/4 夜：関西は _config.yml（Jekyll の exclude）で Pages に出すのを media/ と links/townnotes/ だけにした → その分だけ数える
        _cfg = subprocess.run(["git", "-C", _path, "show", "origin/main:_config.yml"], capture_output=True, text=True).stdout
        _only = ("media/", "links/townnotes/") if "exclude:" in _cfg else None
        # 12/19 夜：関東（akari）は GitHub Pages を使っていない（page.yml が site/ だけを Cloudflare Pages へ）。リポ全部（shots/ai-art 413MB 等）を数えて 907MB の × が出ていた → site/ だけ数える
        if "akari" in _dir and not _only: _only = ("site/",)
        out = subprocess.run(["git", "-C", _path, "ls-tree", "-r", "-l", "origin/main"] + (["--"] + [q.rstrip("/") for q in _only] if _only else []), capture_output=True, text=True, timeout=180).stdout
        tot, big = 0, {}
        for ln in out.splitlines():
            f = ln.split()
            if _only and not ln.split("\t", 1)[-1].startswith(_only): continue
            if len(f) >= 5 and f[3].isdigit():
                n = int(f[3]); tot += n
                top = "/".join(ln.split("\t", 1)[1].split("/")[:2])
                big[top] = big.get(top, 0) + n
        top3 = "・".join(f"{k} {v/1e6:.0f}MB" for k, v in sorted(big.items(), key=lambda x: -x[1])[:3])
        line = f"サイトの大きさ（{_dir}・{'Cloudflare Pages に出す site/' if 'akari' in _dir else 'GitHub Pages の上限1GB'}）：{tot/1e6:.0f}MB（大きい所 {top3}）"
        # 12/28：リール2本で1日65MBふえる（877MB で気づいた）。800MB から知らせて、上限の3日前に片づける
        if tot > 800e6:
            bad.append("× " + line + " → 消してよいのは、全部の投稿先（Instagram・Threads・X・YouTube・TikTok）の投稿の記録で済んだ mp4 だけ。予約中・未投稿・その日以降の日付の物は消さない（11/27 石山寺の未投稿を消して18時の投稿が失敗した）")
        else:
            rows.append("○ " + line)
    except Exception as e:
        rows.append(f"－ サイトの大きさ（{_dir}）：数えられない {e}")

# 12/11 夜 owner「また穴あったのか・全て無くせ・今後も自己改善ループ」：目で見つけた穴の種類を全ページに機械でかける（tools/allcheck/ana.py）
try:
    import subprocess as _sp
    _o = _sp.run([sys.executable, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "ana.py")], capture_output=True, text=True, timeout=240).stdout.strip().split("\n")
    for _l in _o:
        (bad if _l.startswith("×") else rows).append(_l)
except Exception as e:
    rows.append(f"－ 穴さがし：動かない {e}")
# 11/30 owner「検索は落とすな」「キープ出来ていないのは月の問題」：関西の検索が 7日で 2,269→370 回・載ったページ 253→101 に落ちたのに、
# 数字の取り込みが 11/26 で止まっていて誰も気づかなかった → 守る線（の8割）を下回ったら ×、数字が2日より古くても ×。
_LINE = {"kansai": {"idx": 250, "imps": 2000, "clicks": 40}, "kanto": {"idx": 150, "imps": 300}}
try:
    _ks = json.load(open(_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), "stats", "kensaku.json"), encoding="utf-8")).get("rows", [])
    _today = dt.date.today()
    for _site, _ln in _LINE.items():
        _r = sorted([r for r in _ks if r.get("site") == _site], key=lambda r: r.get("day", ""))
        if not _r:
            bad.append(f"× 検索の数字（{_site}）：stats/kensaku.json に行が無い"); continue
        _last = _r[-1]; _age = (_today - dt.date.fromisoformat(_last["day"])).days
        if _age > 2:
            bad.append(f"× 検索の数字（{_site}）：最後が {_last['day']}（{_age}日前）。python3 /mnt/project-files/kanri/gsc/kensaku_fill.py stats/kensaku.json で埋める（asa.md A-2d）")
        _idx = next((r.get("idx") for r in reversed(_r) if isinstance(r.get("idx"), (int, float))), None)
        _msg = []
        for _k, _v in _ln.items():
            _cur = _idx if _k == "idx" else _last.get(_k)
            if isinstance(_cur, (int, float)) and _cur < _v * 0.8: _msg.append(f"{_k} {_cur}（線 {_v}）")
        _line = f"検索（{_site}・{_last['day']}）：載ったページ {_idx}・7日の表示 {_last.get('imps')}・クリック {_last.get('clicks')}"
        if _msg: bad.append("× " + _line + " → 線の8割を下回った：" + "・".join(_msg) + "。その日のうちに原因（載らない理由・重複・リンク切れ・中身の薄さ）を探す")
        else: rows.append("○ " + _line)
except Exception as e:
    rows.append(f"－ 検索の数字：読めない {e}")

# 12/4 owner「管理不足なところ他にもぜんぶないか見ろよ」：月が毎日書くはずの帳面が止まっても誰も気づかなかった
# （検索 11/30・動画の学び 11/25・売れた物 11/20・オーナーが見つけた間違い 11/14）。最後の日付が古ければ ×。
_FRESH = [("stats/shorts-manabi.md", 2, "動画の学び（asa.md B1-3）"), ("stats/shorts.md", 3, "動画の数の写し（asa.md 冒頭・3日ごと）"),
          ("stats/jiritsu.json", 2, "オーナーが見つけた間違いの数（asa.md 自立の線）")]
try:
    import re as _re2
    _B = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    for _f, _days, _what in _FRESH:
        _ds = sorted(_re2.findall(r"20\d\d-\d\d-\d\d", open(_os.path.join(_B, _f), encoding="utf-8", errors="ignore").read()))
        _age = (dt.date.today() - dt.date.fromisoformat(_ds[-1])).days if _ds else 999
        _line = f"帳面の鮮度：{_what} {_f} 最後 {_ds[-1] if _ds else 'なし'}"
        (bad.append("× " + _line + f"（{_age}日前・線 {_days}日）→ その回に書く") if _age > _days else rows.append("○ " + _line))
    # Google がサイトマップを読めていない（検索の帳面の【地図】）
    for _r in [r for r in _ks if r.get("day") == max(x.get("day", "") for x in _ks)]:
        if "取得できませんでした" in (_r.get("map") or ""):
            bad.append(f"× Google がサイトマップを読めていない（{_r['site']}・{_r['day']}）：{_r['map'][:160]} → Search Console で送り直し（夜）・本番の XML を確かめる")
except Exception as e:
    rows.append(f"－ 帳面の鮮度：数えられない {e}")

# 11/30 owner「開催中も絶対漏れないように」「全項目、お出かけも不動産もお買い物もその他も」：
# 検索に出すページ（sitemap-all）が、お客さんに出しているどのページ（新しい土台は links/shin の方）の HTML からもリンクされていなければ ×。
# 11/30 に日程発表前のイルミ21枚がどこからもたどれず、検索に載らない元になっていた。
try:
    import glob as _g, re as _re
    _L = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), "links")
    _locs = _re.findall(r"<loc>https?://[^/]+(/[^<]*)</loc>", open(_os.path.join(_L, "sitemap-all.xml"), encoding="utf-8").read())
    _seen = set()
    _rels = set()
    for _f in _g.glob(_os.path.join(_L, "*.html")) + _g.glob(_os.path.join(_L, "*", "*.html")) + _g.glob(_os.path.join(_L, "shin", "*.html")) + _g.glob(_os.path.join(_L, "shin", "*", "*.html")):
        _r = _os.path.relpath(_f, _L)
        _rels.add(_r[5:] if _r.startswith("shin/") else _r)
    for _rel in _rels:
        _sv = _os.path.join(_L, "shin", _rel)
        _h = open(_sv if _os.path.exists(_sv) else _os.path.join(_L, _rel), encoding="utf-8", errors="ignore").read()
        _h = _re.sub(r"<script.*?</script>", "", _h, flags=_re.S)
        _seen |= set(x.rstrip("/").replace(".html", "") for x in _re.findall(r'href="(/[^"#?]*)', _h))
    _miss = [u for u in _locs if u not in ("/", "") and u.rstrip("/").replace(".html", "") not in _seen]
    _line = f"迷子のページ（関西・検索に出すのにどこからもリンクが無い）：{len(_miss)} / {len(_locs)}"
    if _miss: bad.append("× " + _line + "（" + "・".join(_miss[:30]) + "）→ 一覧（tools/shin/ix.py）か府県のページにリンクを足す")
    else: rows.append("○ " + _line)
except Exception as e:
    rows.append(f"－ 迷子のページ：数えられない {e}")

# 12/2 tools/shin/build.py が IndexError で落ちても `|| true` で隠れ、新しいページが一覧に出なかった → 落ちた回は stats/build-fail.txt に残す。12時間以内なら ×
try:
    import os as _os, datetime as _dt
    _bf = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), "stats", "build-fail.txt")
    _last = [l for l in open(_bf, encoding="utf-8").read().splitlines() if l.strip()][-1:] if _os.path.exists(_bf) else []
    _now = _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=9))).replace(tzinfo=None)
    _hit = [l for l in _last if (_now - _dt.datetime.strptime(l[:16] if len(l) > 11 and l[13] == ":" else l[:10], "%Y-%m-%d %H:%M" if len(l) > 11 and l[13] == ":" else "%Y-%m-%d")).total_seconds() < 12 * 3600]
    if _hit: bad.append("× HPの作り直しが落ちた（stats/build-fail.txt）：" + _hit[0] + " → Actions のログの Traceback を見て直す")
    else: rows.append("○ HPの作り直し（shin build）：12時間以内に落ちていない")
except Exception as e:
    rows.append(f"－ HPの作り直し：数えられない {e}")

# 12/4 夜：同じ催しの1件ページが2枚（ENLIGHTENMENT・上野スカイブリッジ・古代蓮の里）を夜が目で見つけるまで誰も気づかなかった
# → 名前から年・空白・かっこ・よくある言葉を除いて同じになる1件ページを数え、正（SAME）に入っていない組を × にする。
try:
    import re as _re, glob as _gl
    def _norm(t):
        t = _re.sub(r"[（(].*?[）)]|20\d\d|\s|　|・|イルミネーション|ライトアップ|天空回廊", "", t)
        return t.lower()
    _root = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    _same = {}
    for _ln in open(_os.path.join(_root, "tools", "odekake_spot.py"), encoding="utf-8"):
        if _ln.startswith("SAME"): _same = eval(_ln.split("=", 1)[1].split("#")[0])
    _g = {}
    for _f in _gl.glob(_os.path.join(_root, "links", "o", "*.html")):
        _h = open(_f, encoding="utf-8").read(3000)
        if 'noindex' in _h: continue
        _m = _re.search(r"<title>([^｜<]+)", _h)
        if _m: _g.setdefault(_norm(_m.group(1)), []).append(_os.path.basename(_f)[:-5])
    _dup = [v for v in _g.values() if len([i for i in v if i not in _same]) > 1]
    _ak = "/tmp/akari/data/page-spots.json"
    _dupk = []
    if _os.path.exists(_ak):
        _gk = {}
        _d = json.load(open(_ak, encoding="utf-8"))
        for _k, _v in (_d.items() if isinstance(_d, dict) else []):
            if isinstance(_v, dict) and _v.get("title"): _gk.setdefault(_norm(_v["title"]), []).append(_v["title"])
        _dupk = [v for v in _gk.values() if len(v) > 1]
    if _dup or _dupk:
        bad.append(f"× 同じ催しの1件ページが2枚：関西 {len(_dup)}組 {_dup[:3]}・関東 {len(_dupk)}組 {_dupk[:3]} → 関西 tools/odekake_spot.py・関東 scripts/spot_pages.py の SAME に「重複→正」を足す")
    else:
        rows.append("○ 同じ催しの1件ページ：重複なし（関西・関東）")
except Exception as e:
    rows.append(f"－ 同じ催しの1件ページ：数えられない {e}")

print("\n".join(rows))
if bad:
    print("\n直すもの：")
    print("\n".join(bad))
    sys.exit(1)
print("\n機械：全部 ○")
