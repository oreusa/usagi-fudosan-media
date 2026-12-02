# Muse の動画 → 魔導書リール（12/1〜の決まった形）

形（変えない・owner 12/1「形決めたんじゃないん？」）：
表紙＋最初の問い → 本が開く → ページの絵が本物の景色に → 動く映像（Muse）約10カット → 案内ページ → 本が閉じる。声・字・曲つき。

## 流れ
1. 月が Drive「Muse用」フォルダの【月→Muse】毎回の指示書 の ■今回だけ に頼みを書く（形の決まりは指示書の上に固定）。
2. Muse が作って【連絡帳】月⇄Muse に【Muse 済み】を書く。
3. 月：mp4 を落とす → 必要なら tools/upscale/vlist.txt で 4倍 → 各カットを
   `reverse(任意),setpts=PTS/0.85,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale..crop 1080x1920,eq=gamma=1.12:saturation=1.15,unsharp=5:5:0.6`
   （12/2 owner「歩くシーン滑らかに」→ framerate の混ぜはカクつくので minterpolate に。1本3分。出来たら連続6コマを並べてゆがみを見る）。主役が画面から出る物は reverse で主役で終わらせる。
4. 台本 tools/voice/<名>.json（13文＝入り1＋12場面に1文ずつ＋最後の案内1。1本に1つの問いを軸に・話者20・speed .92。最後の文は79秒に収まる長さ）→ voice.yml dispatch。数字は公式で確かめる。
5. 表紙：`python3 tools/muse_reel/cover8.py tools/muse_reel/a/cover-base.jpg cover.png 555 903 165 553 1089 '題' 24`（関東は LIFE NOTE のロゴに差し替え）
6. 入り：`python3 tools/muse_reel/intro.py in.json intro.mp4`（scene＝1カット目の最初の1コマ）
   終わり：`intro.py end.json f.mp4` → `-vf reverse`（scene＝最後のカットの最後の1コマ）
7. つなぎ目合わせ：intro の最後の1コマと1カット目を見比べ、zoompan（2倍に上げてから）で寄りから引く。最後のカットは逆に寄っていく。大阪城は z 1.52/x0 192/y0 336 と z 1.37/x0 138/y0 288。
8. 組み立て：`python3 tools/muse_reel/build6.py spec.json v.mp4`（repo の一番上で。字は1字ずつ浮かぶ・y_align=font で高さをそろえる・英語は金・位置 h*0.115・大きさ36/32）
9. 声を adelay＋amix（曲×0.28）→ loudnorm I=-14 → crf20 1080p → /mnt/project-files/tiktok-<日付>/ に置いて添付で送る。載せ終わったら消す。

10. 入りの光（12/2 owner「開く瞬間まで光る演出をお洒落に」）：intro.py は開く1.6秒前からすきまの光が満ち、開く瞬間が一番明るい（in.json の glow・pre で強さと長さ）。
