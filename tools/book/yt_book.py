#!/usr/bin/env python3
"""YouTube ショートの機械の予約（12/12〜）。

12/12 オーナー「俺は載せへんで」「管理してないからやん」：夜（ChatGPT）はファイルを送る前に人の許可を待つので
予定の回では YouTube に載せられない（12/11 関東・12/12 2本が止まった）。→ Buffer の YouTube の枠で機械が予約する。

  きょうとあすの 関西 ig/reels/D.json（7:30。無い日は 関東 akari reel/yt/D.json）・長尺 yt/long/D.json（20:00・横・regularVideo）を、
  Buffer に YouTube の枠があれば、まだなら予約する。時刻を過ぎていたら 30分後（22時まで）に出す。
  記録 state/yt/D.json。枠が無い・失敗は「!! YouTube」で出す（毎時の回が拾う）。
"""
import json, os, re, sys, urllib.request
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import book  # noqa: E402

ROOT, CFG, JST = book.ROOT, book.CFG, book.JST
AKARI_RAW = "https://raw.githubusercontent.com/oreusa/akari-auto/main/reel/yt/{d}.json"
CHANNELS = """query($o: OrganizationId!) { channels(input: {organizationId: $o}) { id service isDisconnected } }"""
YT_POSTS = """query($o: OrganizationId!, $ch: [ChannelId!], $s: DateTime, $e: DateTime) {
  posts(first: 50, input: {organizationId: $o, filter: {channelIds: $ch, status: [scheduled, sent, error],
        dueAt: {start: $s, end: $e}}}) { edges { node { id dueAt status } } } }"""
CREATE = book.CREATE


def yt_channel():
    if CFG.get("channels", {}).get("youtube"):
        return CFG["channels"]["youtube"]
    for c in book.gql(CHANNELS, {"o": CFG["organizationId"]})["channels"]:
        if c.get("service") == "youtube" and not c.get("isDisconnected"):
            return c["id"]
    return None


def load_akari(d):
    try:
        with urllib.request.urlopen(AKARI_RAW.format(d=d), timeout=30) as r:
            return json.loads(r.read().decode())
    except Exception:
        return None


def title_of(rec):
    if rec.get("yt_title"):
        return rec["yt_title"][:100]
    for ln in rec.get("caption", "").splitlines():
        ln = ln.strip()
        if ln and "http" not in ln and "→" not in ln:
            t, _, rest = ln.partition("。")
            basho = basho_of(rest)
            return (f"{t}｜{basho}" if basho and basho not in t else t)[:100]
    return "おでかけ"


def basho_of(bun):
    """1行目の2つ目の文から「場所 名前」を取る（大阪・住吉区の「住吉大社」→ 大阪・住吉区 住吉大社）。
    12/28：題が「押すと、光が鳴る森」だけで、YouTube で場所の名前を探す人に見つからなかった。"""
    m = re.search(r"^(.*?)「([^」]+)」", bun.split("。")[0])
    if not m:
        return ""
    mae = re.sub(r"(の|で|が|、)+$", "", m.group(1).strip())
    return f"{mae} {m.group(2)}".strip() if len(mae) <= 24 else m.group(2)


def desc_of(rec, area):
    c = rec.get("caption", "")
    url = "https://kanto.townnote.app/odekake" if area == "kanto" else "https://kansai.townnote.app/odekake"
    c = c.replace("詳しくはプロフィールのリンクから", f"詳しくは → {url}")
    if url.split("/odekake")[0] not in c:
        c = c + f"\n\n{url}"
    return c[:4900]


def tsugi_dasu(d):
    """d の前の日に出した時刻の24時間後（前の日の記録が無ければ None）。Buffer の無料の決まり＝1チャンネル24時間に1本。"""
    mae = (datetime.fromisoformat(d) - timedelta(days=1)).strftime("%Y-%m-%d")
    st = book.load(os.path.join(ROOT, "state", "yt", mae + ".json"), {})
    due = [x["due"] for x in st.values() if x.get("id") and x.get("due")]
    return datetime.fromisoformat(f"{mae}T{max(due)}:00+09:00") + timedelta(hours=24) if due else None


def yoyaku_ji(d, area, rec, done, now):
    """いま予約してよい動画なら出す時刻を返す（動画なし・予約ずみ・3回失敗・まだ早い・もう遅い は None）
    12/29：Buffer の YouTube は、全部の客で分け合う1日の数が尽きると、無料の人だけ 08:00 UTC（17:00 JST）まで止まる。
    朝 7:30 は1日の終わりぎわで止まりやすく、止まっている間は予約もできない → 数が戻った 17:00 のすぐ後に予約して出す。
    https://support.buffer.com/articles/temporary-youtube-shorts-limits-Ao73PFhXaG"""
    if not rec or not rec.get("video_url"):
        return None
    if done and ("error" not in done or done.get("tries", 1) >= 3):
        return None
    if now < datetime.fromisoformat(f"{d}T17:01:00+09:00"):
        return None
    dflt = {"kansai": "17:10", "kanto": "19:30", "long": "20:00"}[area]
    due = datetime.fromisoformat(f"{d}T{rec.get('yt_time') or dflt}:00+09:00")
    if int(CFG.get("yt_daily", 1)) < 2:
        due = max(due, tsugi_dasu(d) or due)
    if due <= now + timedelta(minutes=5):
        due = now + timedelta(minutes=10)
        due = due.replace(minute=(due.minute // 5) * 5, second=0, microsecond=0)
    if due.strftime("%Y-%m-%d") != d or due.hour >= 23:
        return None
    return due


def main():
    now = datetime.now(JST)
    if not os.environ.get("BUFFER_API_KEY"):
        print("YouTube: 鍵なし"); return
    ch = yt_channel()
    if not ch:
        print("!! YouTube: Buffer に YouTube の枠がない（オーナーが1回つなぐ）"); return
    for d in [now.strftime("%Y-%m-%d"), (now + timedelta(days=1)).strftime("%Y-%m-%d")]:
        sp = os.path.join(ROOT, "state", "yt", d + ".json")
        st = book.load(sp, {})
        # 12/13 YouTube は1日2本まで（Buffer LimitReachedError）。長尺は日曜だけ・その日は関東ショートを YouTube に出さない
        # （関東ショートはインスタ・TikTok には出る）。順番：関西→長尺→関東。
        lng = book.load(os.path.join(ROOT, "yt", "long", d + ".json"), None)
        if lng and datetime.fromisoformat(d).weekday() != 6:
            lng = None
        src = {"kansai": book.load(os.path.join(ROOT, "ig", "reels", d + ".json"), None),
               # 12/12 長尺（横・3分超）：yt/long/D.json {video_url, yt_title, caption, yt_time(既定 20:00)}
               "long": lng,
               "kanto": None if (lng and lng.get("video_url")) else load_akari(d)}
        if int(CFG.get("yt_daily", 1)) < 2 and (src["kansai"] or {}).get("video_url"):
            src["kanto"] = None  # 24時間に1本なので、関西がある日は関西だけ（関東はインスタに出る）
        s0 = datetime.fromisoformat(f"{d}T00:00:00+09:00").astimezone(timezone.utc)
        z = lambda t: t.isoformat().replace("+00:00", "Z")
        # 12/19 回数の節約：まだ予約していない動画がある日だけ Buffer に聞く
        # 12/22：まだ予約できる時刻でない動画（あすの夜の分）を30分ごとに聞き続けていた（1日約45回）→ 時刻も先に見る。失敗は3回まで
        if not any(yoyaku_ji(d, a, r, st.get(a), now) for a, r in src.items()):
            continue
        have = [x["node"] for x in (book.gql(YT_POSTS, {"o": CFG["organizationId"], "ch": [ch], "s": z(s0),
                                                         "e": z(s0 + timedelta(days=1))})["posts"]["edges"] or [])]
        # 12/15・12/29：前の公開から24時間たたない2本目は Buffer が「1日の投稿の上限」でエラーにする → 1日1本（config の yt_daily 1）。
        # エラーの予約は毎時の回に「!!」で出す。
        for x in have:
            if x.get("status") == "error":
                print(f"!! YouTube 予約がエラー {d} {x.get('dueAt', '')[:16]}（Buffer で公開されていない）")
        have = [x for x in have if x.get("status") != "error"]
        cap = int(CFG.get("yt_daily", 1))
        for area, rec in src.items():
            due = yoyaku_ji(d, area, rec, st.get(area), now)
            if not due:
                continue
            # 同じ日に同じ地域がもう入っていないか（記録が消えた時の二重よけ：その日の YouTube が2本あれば止める）
            if len(have) >= cap:
                st[area] = {"note": f"その日の YouTube がもう{cap}本ある（上限）"}; continue
            inp = {"channelId": ch, "text": desc_of(rec, area), "schedulingType": "automatic", "mode": "customScheduled",
                   "dueAt": z(due.astimezone(timezone.utc)), "source": "townnote-book",
                   "assets": [{"video": {"url": rec["video_url"]}}],
                   "metadata": {"youtube": {"type": "regularVideo" if area == "long" else "short", "title": title_of(rec), "categoryId": "19",
                                            "privacy": "public", "madeForKids": False, "isAiGenerated": True}}}
            try:
                res = book.gql(CREATE, {"input": inp})["createPost"]
                if res["__typename"] != "PostActionSuccess":
                    raise RuntimeError(f"{res['__typename']}: {res.get('message', '')}")
                st[area] = {"id": res["post"]["id"], "due": due.strftime("%H:%M"), "title": title_of(rec)}
                have.append(res["post"])
                print(f"YouTube 予約 {d} {area} {due:%H:%M} {title_of(rec)}")
            except Exception as e:
                st[area] = {"error": str(e)[:300], "tries": (st.get(area) or {}).get("tries", 0) + 1}
                print(f"!! YouTube 予約できない {d} {area}：{str(e)[:200]}")
        if st:
            os.makedirs(os.path.dirname(sp), exist_ok=True)
            json.dump(st, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
