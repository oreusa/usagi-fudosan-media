---
name: TOWN NOTE 関西 / LIFE NOTE 関東
colors:
  ink: "#1D1D1F"
  sub: "#6E6E73"
  line: "#EBEBEB"
  chip: "#F5F5F5"
  bg: "#FFFFFF"
  card: "#FFFFFF"
  night-bg: "#0A0E18"
  night-card: "#121826"
  night-ink: "#F5F5F7"
  night-line: "#222A3A"
  odekake: "#F29E4C"
  ie: "#2BB3A3"
  kaitai: "#A98BFF"
  kaimono: "#5CCFA0"
typography:
  family: '-apple-system, BlinkMacSystemFont, "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Noto Sans JP", sans-serif'
  title: 21px
  body: 14px
  small: 12px
rounded:
  pill: 999px
  card: 16px
spacing:
  gutter: 16px
---

## Overview

関西（kansai.townnote.app）と関東（kanto.townnote.app）の地域の HP。中身は「おでかけ・開店閉店・年末年始・家と街の相場・解体の補助」。見る人はスマホで、近くの事を急いで知りたい人。
形は「普通の役目を満たす＋こだわり1つ」。こだわり＝夜の本物の夜空・昼夜のスイッチ・ロゴ・写真・下の固定バー。ほかは静かに。
関西と関東は同じ形（違うのは場所だけ）。片方だけ変えない。

## Colors

- 白地に濃い字（ink）と細い線（line）。色は分野の目印だけに使う（おでかけ＝橙・家＝青緑・解体＝紫・おかいもの＝緑）。1ページに目印の色は1つ。
- 夜（html.nt）は night-* に入れ替える。どの部品も夜で字が消えないこと。
- 紺地・灰地に灰字は使わない（見にくい）。

## Typography

- 書体は1つ（上の family）。大きさは見出し・本文・小さい字の3つに近づける。
- 見出しは1行目で何のページか分かる言葉。詩のような見出しは入口に置かない。
- 「￥」の記号・絵は使わない。値段は「円」と書く。

## Layout

- 1画面で押す物は1つ。枝分かれは1段。2回押せば目当てに着く。
- 同じ形の2列カード。貼り付く部品は下のバー1本だけ。
- MENU はそのページの分野だけ。ほかの分野はいちばん下の小さな「関連リンク」。表紙へ戻る道を必ず付ける。
- 同じ言葉のボタンは押した時の動きを1つに。

## Money links

- お金のリンク（提携・広告）は1ページ1か所、本文の下。広告の印を付ける。
- 台帳（tools/asp.json）に無い提携は置かない。

## Content

- 公式ページで確かめた事だけ。時間・料金・駐車場・休みは公式の言葉どおり。
- 作業用のメモ（「区別」「流用しない」など）をお客さんの欄に出さない。中の名前（月・燈・夜など）を書かない。

## Do not

- 部品の使い回しで見た目だけかぶせる作り直し。
- AI っぽい既定の形（紫の流れる背景・カードの中のカード・見出しの上の四角い絵の札）。
- 写真の丸を大量に並べる（集合体恐怖症）。
