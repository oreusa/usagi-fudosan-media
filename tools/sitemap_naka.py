"""ページの「中身」の指紋（サイトマップの更新日を、本当に中身が変わった日だけ進めるため）。
12/24：関東1,488枚・関西934枚の更新日が毎日ぜんぶ「今日」だった。変わっていたのは、あと何日・ほかの店や催しの件数・
近くの宿の値段・「○年○月○日 確認」・共通の下の段だけ。中身が同じなのに毎日「変わった」と伝えると、Google は更新日を信じなくなる。
→ そのページ自身の文だけを比べる。関西 tools/・関東 scripts/ は同じ物（片方を直したら写す）。"""
import hashlib
import html
import re

# ほかのページの名前や値段が並ぶ段（毎日入れかわる）
HOKA = re.compile(
    r"<h[23][^>]*>(?:(?!</h[23]>).)*(?:近くの宿|近くのホテル|同じ時期に開|ほかの(?:節分|十日えびす|梅|いちご|ひな)|新しく開くお店|ほかのおでかけ|ほかのお店|この街の数字|次の一歩|このお店の方へ)"
    r".*?(?=<h[23][ >]|</main>|$)", re.S)
# 日がたつだけで変わる言葉
HIGAWARI = re.compile(
    r"あと\s*\d+\s*日(?:ではじまります|で終わり(?:ます)?|で開きます)?|きょうまで|今日まで|明日まで|開催中|受付中|まもなく|もうすぐ"
    r"|\d{4}年\d{1,2}月\d{1,2}日\s*(?:更新|確認|時点|に確認)|[（(]\d{1,2}/\d{1,2}\s*時点[)）]|[（(]?\d[\d,]*\s*件[)）]?")
# 件数や前後の店の数を言うだけの文
KAZU = re.compile(r"日程が重なる物が|このお店の前後|同じ時期にほかに|ぜんぶ見る|リンクは広告|(?:きょう|今日|あした|明日)は?(?:お休み|開いて|やって)|このあたりです|★\d|^\d+(?:\.\d+)?km")


def bun(s):
    s = re.sub(r"<!--.*?-->|<(script|style|svg|noscript|nav|footer|header|form)[^>]*>.*?</\1>", " ", s, flags=re.S | re.I)
    m = re.search(r"<main.*</main>", s, re.S)
    s = HOKA.sub(" ", m.group(0) if m else s)
    o = []
    for x in re.split(r"<[^>]+>", html.unescape(s)):
        if KAZU.search(x.strip()):
            continue
        x = x.replace("会場の写真：", "写真：")  # 12/24 呼び方だけの直しで、全ページの更新日を進めない
        x = re.sub(r"[\s・／|｜→（）()]+", "", HIGAWARI.sub("", x))
        if len(x) > 1:
            o.append(x)
    return o


def shimon(s):
    return hashlib.sha1("\n".join(bun(s)).encode()).hexdigest()[:16]
