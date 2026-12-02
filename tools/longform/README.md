# 長尺YouTube（1本2か所・横長・約3分）

- 12/2 owner「2本づつ」「あしたからも長尺も出るように」。毎日1本：関西と関東を1日ずつ交互。
- 例：12/3 関西（神戸＋大阪城）・12/4 関東（よみうり＋あしかが）・12/5 関西（中之島＋12/4の関西）…
  その日の長尺＝同じ地域の、前の2本のリール（もう出した物）。
- 作る：前の日 16:10 の回。spec を書く → 声3文（tools/voice/lf-MMDD.json → voice.yml）→
  `python3 tools/longform/lf.py tools/longform/spec/lfMMDD.json <作業dir> media/mihon/lfMMDD/lf.mp4`
  → index.html と poster → main へ PR（月が merge）→ 夜へ【月→夜】（YouTube ふつうの動画・公開 当日20:00）。
- 100MB を超えない（GitHub の上限）。出来たら音つきで通して、冒頭・つなぎ・表を等倍で見る。

## spec（lf1202.json が見本）
- title_en：関西＝KANSAI  WINTER  LIGHTS  2026 ／関東＝KANTO  WINTER  LIGHTS  2026（季節で変える）
- q：問い2行。chapters[2]：name・short・video（縦のリールmp4）・open[冒頭に使う秒2つ・物が映らない所]・jp[2行]・en・info[[見出し,値]4つ]
- bridge：つなぎ2行。compare：[見出し,A,B] 6行。conclusion：1行のまとめ（事実だけ）
- 声3文：①問い＋「2か所を続けて見ていきます」②つなぎ（事実だけ）③くらべのまとめ＋「保存して…」
