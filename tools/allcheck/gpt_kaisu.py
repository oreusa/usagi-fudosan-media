"""11/26 オーナー「全部仕組みづくり」「もっとよくしていこう仕組みも全て」
GPT（夜・雫・汐）の予定が、今日決めた回だけ動いたかを数える。月が目で数えると抜けを見落とす。
使い方: python3 tools/allcheck/gpt_kaisu.py <燈への報告を download した text のファイル> [YYYY-MM-DD]
× がある時は終わりの値が 1。予定の正は夜の指示書 ■1（予定を変えたらこの YOTEI も同じ日に直す）。"""
import datetime as dt
import re
import sys

# (名前, 報告の頭, 決まった時刻)
YOTEI = [
    ("夜 うさぎの回", "【夜 この回】", ["07:00", "10:30", "13:30", "16:30", "19:30"]),
    ("夜 HP中身", "【夜 HP中身】", ["09:00", "12:00", "15:00", "21:00"]),
    # 12/2 夜の答え：動いている ROOM の予定は 7:25・20:20・22:30 の3つ（12:30 は楽天の自動審査で停止中・6:40/17:30 は無い）
    ("ROOM 雫・凪", ("【雫開始】", "【凪開始】"), ["07:25", "20:20", "22:30"]),
    ("汐", "【汐】", ["07:45"]),
    # 12/1 23:30 owner「抜けてるとか動いてないとか…素晴らしい仕組み作りせな無理」→ 夜の回を全部ここに
    ("夜 1件の中身", "【夜 1件の中身", ["08:30", "10:00", "12:00", "14:30", "17:00", "21:30"]),
    # 夜中の「夜 追加」は【新事業】の報告に書かれるのでここでは数えない（12/2 見張りの誤り）
]
YOYUU = 75  # 回が始まってから報告が出るまで待つ分

text = open(sys.argv[1], encoding="utf-8-sig").read()
jst = dt.timezone(dt.timedelta(hours=9))
now = dt.datetime.now(jst)
day = sys.argv[2] if len(sys.argv) > 2 else now.date().isoformat()
bad, rows = [], []
# 12/3 夜が「12/3 07:00 JST枠」と書くと日付が合わず「来ていない」になった（07:00 の回は来ていた）→ M/D の形も同じ日として読む
_y, _mo, _d = day.split("-")
DAYS = (day, f"{int(_mo)}/{int(_d)}", _mo + _d)
# 12/11 指示書 v3 から夜は「1211 07:00」「1211 0700」と書く → この形も同じ日として読む（07:00 の回が来ていたのに「来ていない」と出た）
def same_day(l):
    return day in l or re.search(r"(?<![\d/])" + DAYS[1] + r"(?![\d])", l) is not None or re.search(r"(?<!\d)" + DAYS[2] + r"(?!\d)", l) is not None
def hm(l):
    m = re.search(r"(?:" + day + r"|(?<![\d/])" + DAYS[1] + r"|(?<!\d)" + DAYS[2] + r")\s+(\d{1,2}):?(\d\d)(?!\d)", l)
    if not m:  # 12/25「1225 13時枠」の書き方（時だけ）も読む
        m = re.search(r"(?:" + day + r"|(?<![\d/])" + DAYS[1] + r"|(?<!\d)" + DAYS[2] + r")\s+(\d{1,2})()時", l)
    return int(m.group(1)) * 60 + int(m.group(2) or 0) if m else None
nowm = now.hour * 60 + now.minute if day == now.date().isoformat() else 24 * 60 + YOYUU
# 12/11 ROOM は 12/7 から GPT の審査で投稿止まり（既知）。【夜 ROOM 再開】が来るまで ROOM の × は出さない（毎時同じ警報が出て本物が埋もれる）
ROOM_ON = any(l.lstrip('*# ').startswith('【夜 ROOM 再開】') for l in text.splitlines())
# 12/11 指示書 v3（仕事12個を上から回す）に替えた日からは、HP中身・1件の中身・汐 の決まった時刻は無い → その3つは数えず、【夜 この回】の間が150分より空いたら ×（7:00〜23:00）
V3 = day >= "2026-12-11"
if V3:
    kk = sorted(x for x in (hm(l) for l in text.splitlines() if l.lstrip("*# ").startswith("【夜 この回】") and same_day(l)) if x is not None)
    last = kk[-1] if kk else 7 * 60
    aida = 270 if day >= "2026-12-23" else 150  # 12/23 使用を節約：夜は1日4回（9・13・17・21時）→ 4時間半まで待つ。回を増やしたら 150 に戻す
    if 7 * 60 + aida <= nowm <= 23 * 60 + YOYUU and min(nowm, 23 * 60) - last > aida:
        bad.append(f"× 夜 この回：{(min(nowm, 23 * 60) - last) // 60}時間{(min(nowm, 23 * 60) - last) % 60}分 来ていない（最後 {last // 60:02d}:{last % 60:02d}・{day}・来た {len(kk)}回）")
    else:
        rows.append(f"○ 夜 この回（v3）：{len(kk)}回・最後 {last // 60:02d}:{last % 60:02d}")
for name, head, times in YOTEI:
    if name.startswith('ROOM') and not ROOM_ON: continue
    if V3 and name in ("夜 HP中身", "汐", "夜 1件の中身", "夜 うさぎの回"): continue  # うさぎの回も間（150分）で見る。夜は回の時刻を 13:13 のように書く
    got = sorted(x for x in (hm(l) for l in text.splitlines() if l.lstrip("*# ").startswith(head if isinstance(head, tuple) else (head,)) and same_day(l)) if x is not None)
    # 12/1 数でなく回ごとに見る：時刻の10分前〜YOYUU分後に報告があれば○（1行は1回にだけ使う）
    miss, ok = [], 0
    for t in times:
        tm = int(t[:2]) * 60 + int(t[3:])
        if nowm < tm + YOYUU: continue
        hit = next((g for g in got if tm - 10 <= g <= tm + YOYUU), None)
        if hit is None: miss.append(t)
        else: got.remove(hit); ok += 1
    if miss:
        bad.append(f"× {name}：来ていない回 {'・'.join(miss)}（{day}・来た {ok}回）")
    else:
        rows.append(f"○ {name}：{ok}回")
# 12/2 owner「整理と管理しとけ」：ROOM は予定に加えて、夜が今ある回で1〜3件ずつ載せる（【月→夜】1202 1150）。22時を過ぎて0件なら ×
ROOM_MIN = 30
nr = sum(1 for l in text.splitlines() if l.lstrip("*# ").startswith("【夜 ROOM載せた】") and day in l)
# 12/2 17:00 owner「毎回漏れある・なんで治んないの」→ 22時まで待たず、夜のうさぎの回が1回終わるごとに5件ずつ増えているかを見る
# （【月→夜】1202 1150：夜は自分の回ごとに5件。1回の報告行に何件か書くので、行の「#番号」も数える）
nr_items = 0
for l in text.splitlines():
    if l.lstrip("*# ").startswith("【夜 ROOM載せた】") and day in l:
        nr_items += max(1, len(re.findall(r"#\d{1,3}", l)))
passed = sum(1 for t in YOTEI[0][2] if nowm >= int(t[:2]) * 60 + int(t[3:]) + YOYUU)
need = 5 * passed if day >= "2026-12-02" else 0
if ROOM_ON and ((nowm >= 22 * 60 and nr_items < ROOM_MIN and day >= "2026-12-03") or nr_items < need):
    bad.append(f"× 夜 ROOM載せた：{nr_items}件（{day}・うさぎの回 {passed}回ぶんの目安 {max(need, ROOM_MIN if nowm >= 22 * 60 else 0)}件。【夜 ROOM載せず】の理由を見て、その回に直す）")
else:
    rows.append(f"○ 夜 ROOM載せた：{nr_items}件")
print("\n".join(rows))
if bad:
    print("\n来ていない回：")
    print("\n".join(bad))
    sys.exit(1)
print("\nGPT の回：全部 ○")
