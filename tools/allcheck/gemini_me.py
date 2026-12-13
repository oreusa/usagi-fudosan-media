#!/usr/bin/env python3
"""12/12 夜 owner が鍵を作った Gemini（Google AI Studio・無料枠）で、本番の画面の写真を「人の目」で見る。
文字を数える機械（ana.py・hen.py）では見つからない種類＝字が背景に重なって読めない・はみ出し・重なり・空の枠・
同じ物の中で言っている事が食い違う（例「1/1・2休業　元日 営業」）・終わった日付が「きょう」「これから」で出ている、を拾う。
使い方: GEMINI_API_KEY=… python3 tools/allcheck/gemini_me.py <shot_urls.js の出力フォルダ> → 「？ 目（関西）URL｜どこ｜何｜直し方」の行
鍵は GitHub の secret だけに置く（リポジトリ・帳面に書かない）。"""
import os, sys, re, json, time, base64, io, urllib.request, urllib.error
from PIL import Image
D = sys.argv[1]; KEY = os.environ.get("GEMINI_API_KEY", "")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
if not KEY: print("？ 目：GEMINI_API_KEY が無い（secret を入れる）"); sys.exit(0)
log = open(os.path.join(D, "log.txt"), encoding="utf-8").read().split("\n") if os.path.exists(os.path.join(D, "log.txt")) else []
url = {}
for l in log:
    m = re.match(r"(\d+) sd (\S+)", l)
    if m: url[m.group(1)] = m.group(2)
P = """これは日本のお出かけ・お買い物・不動産の情報サイトを、スマホ（幅390）で撮った画面の一部です。今日は {today}（日本時間）。
読む人の目で、直すべき所だけを探してください。見る所：
1 字が背景の絵・写真に重なって読めない、薄くて読めない
2 字や枠のはみ出し・重なり・切れ・空の枠・壊れた絵
3 同じ項目の中で言っている事が食い違う（例「1/1・2休業」なのに「元日 営業」）
4 もう過ぎた日付・時刻なのに「きょう」「これから」「受付中」と出ている
5 意味の通らない文・中のメモのような字（未確認・不明・TODO など）
画面の途中に出る黒い丸いメニューの帯（ホーム・おでかけ…MENU）は、画面に固定の帯を縦長に撮ったため途中に写るだけなので書かない。デザインの好み・情報の量の多さは書かない。確かな物だけ。
答えの形：1つ1行「どこ（見出しや店名）｜何がおかしい｜直し方」。何も無ければ「なし」の1行だけ。"""
T0 = time.time(); LIMIT = float(os.environ.get("GEMINI_MIN", "22")) * 60   # 12/12 1回目が無料枠の上限で45分を超えた → 時間で切って、見た分だけ出す
err = []
today = time.strftime("%Y-%m-%d %H:%M", time.gmtime(time.time() + 9 * 3600))
out = []
for f in sorted(os.listdir(D)):
    m = re.match(r"(\d+)-sd\.png$", f)
    if not m: continue
    u = url.get(m.group(1), f); site = "関東" if "kanto" in u else "関西"
    im = Image.open(os.path.join(D, f)).convert("RGB")
    H = min(im.height, int(os.environ.get("GEMINI_H", "3000")))   # 12/12 2回目：9ページ×4枚で 429 が36回 → 上から2枚だけ
    for y in range(0, H, 1500):
        if time.time() - T0 > LIMIT: break
        b = io.BytesIO(); im.crop((0, y, im.width, min(y + 1600, H))).save(b, "JPEG", quality=82)
        body = {"contents": [{"parts": [{"text": P.format(today=today)}, {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}}]}],
                "generationConfig": {"temperature": 0}}
        rq = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                                    data=json.dumps(body).encode(), headers={"x-goog-api-key": KEY, "Content-Type": "application/json"})
        for t in range(3):
            try:
                r = json.load(urllib.request.urlopen(rq, timeout=90)); break
            except urllib.error.HTTPError as e:
                r = None; err.append(f"{e.code}")
                if e.code == 429: time.sleep(min(60, int(e.headers.get("Retry-After") or 30)))
                else: break
            except Exception as e:
                r = None; err.append(type(e).__name__); time.sleep(10)
        if not r: out.append(f"？ 目（{site}）{u}：Gemini が答えない"); continue
        txt = "".join(p.get("text", "") for c in r.get("candidates", []) for p in c.get("content", {}).get("parts", []))
        for l in txt.strip().split("\n"):
            l = l.strip(" -*・")
            if l and l != "なし" and "｜" in l: out.append(f"？ 目（{site}）{u} y{y}｜{l[:200]}")
        time.sleep(13)   # 無料枠の1分あたりの数を超えない（12/12 5秒では 429 が続いた）
if err: out.append(f"？ 目：Gemini のエラー {len(err)}回（{' '.join(sorted(set(err)))}）・{int((time.time()-T0)/60)}分")
print("\n".join(out) if out else "○ 目：直す所なし")
