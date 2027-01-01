"""人気の作品の催しのページに「行く前に読む」を1つ足す（楽天の広告リンク）。

12/28 まで、ジョジョ・ポケモンなどの催しのページには買える物が1つも無かった。催しを見に来る人は作品が好きな人なので、
その作品の漫画・絵本・ゲームを楽天でさがすリンクを出す。値段や在庫は書かない（変わるため）。
関西 tools/sakuhin.py と関東 scripts/sakuhin.py は同じ中身。片方を直したら、もう片方も直す。
"""
import html
import re
import urllib.parse

RAKU = "https://hb.afl.rakuten.co.jp/hgc/58b50f43.00cd84ff.58b50f44.4872e82d/?pc="
# （題に入る言葉, 出す名前, 種類）。種類は、その作品で本当に売っている物だけ
SAKUHIN = [(re.compile(kotoba), namae, shurui) for kotoba, namae, shurui in (
    ("ジョジョ", "ジョジョの奇妙な冒険", "漫画"), ("呪術廻戦", "呪術廻戦", "漫画"), ("鬼滅", "鬼滅の刃", "漫画"),
    ("NARUTO|ナルト", "NARUTO", "漫画"), ("ヒーローアカデミア|ヒロアカ", "僕のヒーローアカデミア", "漫画"),
    ("シンデレラグレイ", "ウマ娘 シンデレラグレイ", "漫画"), (r"遊.?戯.?王|高橋和希", "遊戯王", "漫画"),
    ("シティーハンター|CITY HUNTER", "シティーハンター", "漫画"), ("薬屋のひとりごと", "薬屋のひとりごと", "漫画"),
    ("ハイキュー", "ハイキュー!!", "漫画"), ("ダンジョン飯", "ダンジョン飯", "漫画"), ("チェンソーマン", "チェンソーマン", "漫画"),
    (r"SPY.?FAMILY", "SPY×FAMILY", "漫画"), ("ブルーロック", "ブルーロック", "漫画"), ("フリーレン", "葬送のフリーレン", "漫画"),
    ("推しの子", "【推しの子】", "漫画"), ("ONE PIECE|ワンピース", "ONE PIECE", "漫画"), ("進撃の巨人", "進撃の巨人", "漫画"),
    (r"Dr\.STONE|ドクターストーン", "Dr.STONE", "漫画"), ("桃源暗鬼", "桃源暗鬼", "漫画"), ("アオのハコ", "アオのハコ", "漫画"),
    ("寄生獣", "寄生獣", "漫画"), ("ゴールデンカムイ", "ゴールデンカムイ", "漫画"), ("文豪ストレイドッグス", "文豪ストレイドッグス", "漫画"),
    ("名探偵コナン|コナンランド", "名探偵コナン", "漫画"), ("ちいかわ", "ちいかわ", "漫画"), ("ドラえもん|藤子", "ドラえもん", "漫画"),
    ("しんちゃん", "クレヨンしんちゃん", "漫画"), ("こどものとも|ぐりとぐら", "ぐりとぐら", "絵本"), ("パンどろぼう", "パンどろぼう", "絵本"),
    ("ムーミン", "ムーミン", "絵本"), ("ミッフィー", "ミッフィー", "絵本"), ("ポケモン|ポケットモンスター", "ポケモン", "ゲーム"),
    ("ガンダム", "ガンダム", "プラモデル"), ("プリキュア", "プリキュア", "おもちゃ"), ("仮面ライダー", "仮面ライダー", "おもちゃ"),
    ("暗殺教室|松井優征", "暗殺教室", "漫画"), ("萩尾望都|ポーの一族", "ポーの一族", "漫画"), ("しろたん", "しろたん", "ぬいぐるみ"),
    ("すみっコ", "すみっコぐらし", "ぬいぐるみ"), ("シナモロール|サンリオ", "サンリオ", "ぬいぐるみ"), ("カービィ", "星のカービィ", "ぬいぐるみ"),
)]
# 1/1 食べ物の催し（駅弁大会・チョコの催し・鍋の祭り）。行けない人・会場で買い足せない人が、同じ種類の物を取り寄せられるように。
# （題に入る言葉, リンクの文, さがす言葉）。会場の品と同じ物とは書かない
TABEMONO = [(re.compile(kotoba), bun, sagasu) for kotoba, bun, sagasu in (
    ("駅弁", "冷凍の駅弁を取り寄せる", "駅弁 冷凍"),
    ("ショコラ(?!を作)|チョコレートパラダイス|バレンタインチョコ|チョコフェス|本店 バレンタイン|バレンタイン合同催事", "バレンタインのチョコを取り寄せる", "バレンタイン チョコレート"),
    ("鍋(?:フェス|グランプリ|祭)", "ご当地の鍋セットを取り寄せる", "ご当地 鍋セット"),
)]
TSUKURU = re.compile("作ろう|づくり|作り|教室")
MIDASHI = {"漫画": "行く前に読む", "絵本": "行く前に読む"}


def ichiran_link(kotoba, bun):
    """一覧のページの「あわせて見る」に置く1行（広告リンク。list.js が別の窓で開く）"""
    return [bun, RAKU + urllib.parse.quote("https://search.rakuten.co.jp/search/mall/" + urllib.parse.quote(kotoba, safe="") + "/", safe="")]


def dan(title):
    """催しの題から「行く前に読む」の1段を返す。作品の催しでなければ空の文字"""
    for kotoba, namae, shurui in SAKUHIN:
        if kotoba.search(title):
            sagasu = "https://search.rakuten.co.jp/search/mall/" + urllib.parse.quote(f"{namae} {shurui}", safe="") + "/"
            url = html.escape(RAKU + urllib.parse.quote(sagasu, safe=""))
            return (f'<h2>{MIDASHI.get(shurui, "作品の" + shurui)}</h2><p class="cap">楽天市場でさがします（PR）</p>'
                    f'<ul class="yl"><li><a href="{url}" target="_blank" rel="nofollow noopener sponsored" data-k="1件｜作品 {html.escape(namae)}">'
                    f'「{html.escape(namae)}」の{shurui}<span>楽天市場</span></a></li></ul>')
    for kotoba, bun, kotoba2 in TABEMONO:
        if kotoba.search(title) and not TSUKURU.search(title):
            sagasu = "https://search.rakuten.co.jp/search/mall/" + urllib.parse.quote(kotoba2, safe="") + "/"
            url = html.escape(RAKU + urllib.parse.quote(sagasu, safe=""))
            return (f'<h2>行けない時は、お取り寄せ</h2><p class="cap">楽天市場でさがします。会場の品とはちがいます（PR）</p>'
                    f'<ul class="yl"><li><a href="{url}" target="_blank" rel="nofollow noopener sponsored" data-k="1件｜作品 {html.escape(kotoba2)}">'
                    f'{html.escape(bun)}<span>楽天市場</span></a></li></ul>')
    return ""
