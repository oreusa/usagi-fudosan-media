"""12/12 駅のページ（/uru-eki-<id>）：「〇〇駅 土地 値段・家を売る」で探す人へ。大手の駅ページ（売却相場の型）に無い物で勝つ：
国の地価公示の地点（駅からの距離つき・1㎡の値段・1年の動き）＋その市区で2025年度に売れた家の平均（レインズ）＋受け持つ家庭裁判所＋市の解体の補助。
薄い駅は作らない：住宅地の地点が3つ以上ある駅だけ。毎日 add で数個ずつ出す（出した駅と日は eki_list.json）。
データ：国土数値情報 地価公示 L01-26（大阪 27・兵庫 28）を駅ごとにまとめた eki_chika.json（12/12 Actions の url-probe で取った）。
使い方: python3 tools/uru_guide/eki.py add 3 [YYYY-MM-DD]  ／ show"""
import hashlib, json, os, sys, datetime
H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(H + "/eki_chika.json", encoding="utf-8"))
F = H + "/eki_list.json"
MIN = 3
NEAR = 2000  # 駅から2km までの地点だけ（5km 先は「駅のまわり」ではない）


def rich(k):
    return sum(1 for x in D[k] if x["yo"] == "住宅" and x["m"] <= NEAR)


def slug(k):
    pf, st = k.split("|")
    return ("o" if pf == "大阪府" else "h") + hashlib.md5(k.encode()).hexdigest()[:6]


def cands():
    return sorted([k for k in D if rich(k) >= MIN], key=lambda k: (-rich(k), k))


if __name__ == "__main__":
    d = json.load(open(F, encoding="utf-8")) if os.path.exists(F) else {"about": "出した駅のページ（駅のキー→出した日）", "eki": {}}
    if sys.argv[1:2] == ["daily"] and (sys.argv[3] if len(sys.argv) > 3 else datetime.date.today().isoformat()) in d["eki"].values():
        print("きょうの分は済み"); sys.exit(0)  # 12/12 link-stats が毎回呼ぶ＝1日1回だけ足す
    if sys.argv[1:2] in (["add"], ["daily"]):
        k = int(sys.argv[2]); day = sys.argv[3] if len(sys.argv) > 3 else datetime.date.today().isoformat()
        o = [x for x in cands() if x.startswith("大阪") and x not in d["eki"]]
        h = [x for x in cands() if x.startswith("兵庫") and x not in d["eki"]]
        todo = [x for ab in zip(o, h) for x in ab][:k] or (o + h)[:k]
        for x in todo: d["eki"][x] = day
        json.dump(d, open(F, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("足した", todo)
    else:
        print("候補", len(cands()), "済み", len(d["eki"]))
