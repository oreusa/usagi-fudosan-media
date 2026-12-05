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

## 横長の絵から作る形（12/5〜・閃を使わない）
- owner 12/4「長尺横画面できないの？」「使用がきつい」→ 夜（GPT）が横16:9の絵を場所ごと6枚 → 月が動かす。
- 章：`python3 tools/longform/yoko_ch.py <章.json> <作業dir> <章.mp4>`（章.json＝voice_dir と segs[{img, lines, seed}]。1枚ずつ hikari_ugoki.py を HU_W=1920 HU_H=1080 で）。声はリールの13文をそのまま使い、その日に古くなる文（「12月5日は〜」等）は外して lf-MMDD の4文目以降で言い直す。
- spec に "landscape": 1 と、chapters[].video に章.mp4 → lf.py は両わきの案内の代わりに、左の章の札（最初7秒）と下の案内の帯（最後16秒）を重ねる。見本 lf1206。
- !!! 12/5 16:52 owner（lf1206 横画面の試し）「長尺動かないし変」「画質悪い」→ 絵を寄せて光らせるだけでは「動画」にならない（恐竜の時と同じ失敗）。長尺は閃の本物の動画（リール）で作る形に戻した（lf1206 v2）。画質：章 crf17・仕上げ crf20 medium（100MB 未満を確かめる）。横画面は閃の横の動画が無い限りやらない。
- !!! 12/5 19:18 owner「どれ？の話し方変すぎる」→ 声の1文目に「〜はどれ？」の問いを使わない（VOICEVOX の上がり調子が変）。「この冬の〇〇の光を、2か所続けて見ていきます。まずは、〇〇から。」の形に。画面の題の「行きたい光は？」はそのまま。
