# mk17.py yn|ar : 12/17〜 新しい形（owner 12/15「伸びない」→ 0秒から山場・約38秒）。mk16 の本の設定はそのまま、最後の案内ページだけに使う。
#  cut1 = 山場のカットを全画面＋つかみの字（hook17.py）＋つかみの声を0.3秒から
#  cut2〜8 = 1カット約3.4〜5秒（声の長さ＋0.6秒）・直に切る・声 idx0〜6
#  最後 = 本の案内ページ（end.json を逆再生）・案内の声 idx7＋締めの声 x1
# 使い方：動画を /tmp/h17/m/<名>.mp4 に置き python3 tools/muse_reel/mk17.py yn → jobs.txt → sc-last.png → intro.py end.json end-fwd.mp4 → 逆再生 outro.mp4 → mixv.py
import json, sys, os, copy, wave, subprocess as sp
R = '/home/user/usagi-fudosan-media'; H = os.environ.get('H', '/tmp/h17')
r = sys.argv[1]; W = f'{H}/{r}'; os.makedirs(W + '/p', exist_ok=True); M = f'{H}/m'
VO = {'yn': 'shots/voice/yumenarie-1217', 'ar': 'shots/voice/artrink-1217', 'md': 'shots/voice/midosuji-1218', 'yf': 'shots/voice/yoyogi-1218', 'km': 'shots/voice/kobe-1219', 'od': 'shots/voice/odaiba-1219', 'tt': 'shots/voice/taiyou-1220', 'hr': 'shots/voice/haruna-1220'}[r]; VX = VO + 'x'
v = lambda n: f'{VO}/20-{n:02d}.wav'
def dur(f): w = wave.open(f); return w.getnframes() / w.getframerate()
MAP = {k: f'{r}-{k:02d}' for k in range(1, 9)}
for kv in sys.argv[2:]: k, s = kv.split('='); MAP[int(k)] = s
CAP = {'yn': [("夢幻龍の回廊", "The dream dragon"), ("絵行灯の道 約100m", "100 m of lanterns"), ("手作りの竹行灯", "Handmade bamboo lights"), ("ききょう灯りの庭", "Bellflower lights"),
              ("明智光秀ゆかりの谷性寺", "Kokusho-ji"), ("灯華和傘の社", "Glowing umbrellas"), ("光の海のくじら", "A whale of light"), ("ペット同伴OK", "Pets welcome")],
       'ar': [("横浜 アートリンク", "Art Rink, Yokohama"), ("22回目の冬", "22nd winter"), ("Ice Coming Together", "This year's theme"), ("明治〜大正の倉庫", "Built 1911–1913"),
              ("大人2,000円・1/4から1,700円", "Skates included"), ("付添観覧300円", "Watch for 300 yen"), ("12/19〜25は22時まで", "Till 10 pm, Dec 19–25"), ("2027年2月14日まで", "Until Feb 14")],
       'md': [("", ""), ("全長約4km・5つのエリア", ""), ("1940年代から現代へ", ""), ("エリアごとに色が変わる", ""), ("北御堂のデジタルアート", ""), ("梅田吸気塔のライトアップ", ""), ("2027年5月で開通90年", ""), ("17時ごろ〜翌1時", "")],
       'yf': [("", ""), ("代々木公園で初開催", ""), ("17の光のゾーン", ""), ("歌声に合わせて光る30mの木", ""), ("足元に光の絵", ""), ("360個以上のランタン", ""), ("高さ約3mの光のドーム", ""), ("日時指定・会場の当日券なし", "")],
       'km': [("", ""), ("12/19〜25・入場無料", ""), ("白い7mのツリー", ""), ("光るいす・テーブル", ""), ("ドローン500機・約15分", ""), ("花火は17:45ごろ 約5分", ""), ("開港160年のプレイベント", ""), ("今夜のドローン 17:30・20:00", "")],
       'od': [("", ""), ("お台場海浜公園", ""), ("横幅250mの噴水", ""), ("18:40 いつもの噴水ショー", ""), ("19:00 音楽花火＋シャワー噴水", ""), ("音楽に合わせて上がる花火", ""), ("約1,300発・約5分", ""), ("展望デッキは混みます", "")],
       'tt': [("", ""), ("万博記念公園・太陽の広場", ""), ("1970年×2025年 ふたつの万博", ""), ("約5分は 落合陽一さんの演出", ""), ("17:00〜21:00 約15分おき", ""), ("園路にやさしい灯り", ""), ("お祭り広場でラーメンEXPO", ""), ("観覧無料・入園料450円", "")],
       'hr': [("", ""), ("榛名湖の南側", ""), ("約20万球の光", ""), ("御沼おかみ神社の竹灯籠", ""), ("18:00 湖畔でアカペラ", ""), ("間近で斜めに上がるスターマイン", ""), ("20:00から約10分", ""), ("冬用タイヤかチェーンを", "")]}[r]
HOOK = {'yn': ["京都・亀岡、竹林に光の龍", "12月26日まで"], 'ar': ["横浜・赤レンガで夜スケート", "12/19〜25は22時まで"],
        'md': ["大阪・御堂筋、4kmの光の道", "12月31日まで"], 'yf': ["代々木公園に、光の森", "1月11日まで"],
        'km': ["神戸の港、今夜ドローンのあと花火", "12/19（土）17:30から"], 'od': ["お台場、今夜は音楽花火", "12/19（土）19:00から約5分"],
        'tt': ["太陽の塔が光る夜、今週は今夜まで", "12/20（日）17:00〜21:00"], 'hr': ["榛名湖、今夜20時に花火", "12/20（日）約10分"]}[r]  # 12/16 夜の見直し：地名と期限を初コマから
sp.run(['python3', 'tools/muse_reel/hook17.py', f'{W}/hook.png', *HOOK], check=True, env={**os.environ, 'HOOK_Y': '0.70'})  # 景色の主役（龍・倉庫）を隠さないよう下へ
x0 = dur(f'{VX}/20-00.wav'); d1 = round(max(4.0, 0.3 + x0 + 0.45), 2)
segs = []; jobs = []; miss = []
# 12/16 owner「もっと動きを入れないとおもんなくなる」→ MOVE=1 で1カットごとに寄る・横・引く・上へ を交互に足す（zoompan・1コマずつ）
_N = 'on/(30*4.6)'; A = os.environ.get('AMP', '0.12')
MV = [f"scale=1296:2304,zoompan=z='1+{A}*{_N}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30",
      f"scale=1296:2304,zoompan=z='1+{A}':x='(iw-iw/zoom)*(1-{_N})':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30",
      f"scale=1296:2304,zoompan=z='1+{A}-{A}*{_N}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30",
      f"scale=1296:2304,zoompan=z='1+{A}':x='iw/2-iw/zoom/2':y='(ih-ih/zoom)*(1-{_N})':d=1:s=1080x1920:fps=30"]
for k in range(1, 9):
    if MAP[k] == '-': continue  # 7=- でそのカット（字と声ごと）を外す（12/16 閃が描き直せない時の逃げ道）
    src = MAP[k]; n, _, fl = src.partition(':'); p = f'{W}/p/p{k:02d}.mp4'; mp = f'{M}/{n}.mp4'
    d = d1 if k == 1 else round(max(3.4, dur(v(k - 2)) + 0.6), 2)
    still = not os.path.exists(mp) and os.path.exists(f'{M}/{n}.png')  # 12/17 閃の動画が上限の日は絵＋カメラの動き
    if still:
        mv = MV[k % 4]
        cool = 'colorbalance=rs=-0.18:rm=-0.12:bs=0.22:bm=0.14,hue=s=0.55,' if 'c' in fl else ''  # c＝白〜青寄りに（エリアごとの色の違い）
        vf = f"{cool}scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,{mv},eq=gamma=1.08:saturation=1.08,unsharp=5:5:0.5"
        inp = f'-loop 1 -framerate 30 -t {d+0.6} -i {M}/{n}.png'
        if k == 1:
            jobs.append(f'ffmpeg -v error -y {inp} -loop 1 -t {d+0.6} -i {W}/hook.png -an -filter_complex "[0:v]{vf}[b];[1:v]format=rgba,fade=t=out:st={d-0.35:.2f}:d=0.3:alpha=1[h];[b][h]overlay=0:0:shortest=1" -t {d+0.6} -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p {p}')
        else:
            jobs.append(f'ffmpeg -v error -y {inp} -an -vf "{vf}" -t {d+0.6} -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p {p}')
    elif not os.path.exists(mp): miss.append(n); continue
    if not still:
     L = float(sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp]).decode())
     sx = round(min(1.0, (L - 0.15) / (d + 0.1)), 3)  # 5秒の閃をほぼ等速（カットが4.85秒より短いので速くならない）
     ex = (',hflip' if 'f' in fl else '') + (',reverse' if 'r' in fl else '')
     zc = 'crop=iw/1.3:ih/1.3:(iw-iw/1.3)/2:0,' if 'z' in fl else ''  # z＝上寄りに1.3倍（12/16 冒頭の龍を近く大きく）
     vf = f"{zc}hqdn3d=1.2:1.2:3:3,setpts=PTS/{sx}{ex},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,{MV[k % 4] if os.environ.get('MOVE') else 'null'},eq=gamma=1.08:saturation=1.08,unsharp=5:5:0.7"
     if k == 1:  # つかみの字：0.1秒で出て、カットの終わり0.35秒前に消える
         jobs.append(f'ffmpeg -v error -y -i {mp} -loop 1 -t {d+0.6} -i {W}/hook.png -an -filter_complex "[0:v]{vf}[b];[1:v]format=rgba,fade=t=out:st={d-0.35:.2f}:d=0.3:alpha=1[h];[b][h]overlay=0:0:shortest=1" -t {d+0.6} -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p {p}')
     else:
         jobs.append(f'ffmpeg -v error -y -i {mp} -an -vf "{vf}" -t {d+0.6} -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p {p}')
    j, e = CAP[k - 1]; e = ''; fs = 46 if len(j) <= 11 else 40 if len(j) <= 13 else 34  # 12/16 夜の見直し2：字幕を大きく・英語は外す
    if os.environ.get('BIGCAP'): fs = 66 if len(j) <= 9 else 58 if len(j) <= 11 else 50 if len(j) <= 13 else 44  # 12/17 夜「字幕約1.6倍」
    seg = {'f': p, 'd': d, **({'cut': True} if k > 1 else {})}  # p の番号はカット番号のまま
    if k == 1: seg.update(v=[f'{VX}/20-00.wav'], va=0.3)  # 1カット目は字幕を出さない（つかみの字と重なる）
    else: seg.update(j=j, e=e, fs=fs, v=[v(k - 2)])
    segs.append(seg)
v7 = dur(v(7)); x1 = dur(f'{VX}/20-01.wav'); vb = round(1.0 + v7 + 0.35, 2)
if os.environ.get('NO_X1'):  # 12/16 owner「全部やばい・危機感」→ 最後を短く（締めの声なし・最後まで見られる割合を上げる）
    ED = round(max(float(os.environ.get('ED_MIN', '5.5')), 1.0 + v7 + 1.0), 2); segs.append({'f': f'{W}/outro.mp4', 'd': ED, 'v': [v(7)]})
else:
    ED = round(max(8.0, vb + x1 + 0.9), 2); segs.append({'f': f'{W}/outro.mp4', 'd': ED, 'v': [v(7), f'{VX}/20-01.wav'], 'vb': vb})
json.dump({'segs': segs}, open(W + '/spec.json', 'w'), ensure_ascii=False, indent=0)
open(W + '/jobs.txt', 'w').write('\n'.join(jobs) + '\n')
# 本は 12/7 に OK の形（布の表紙 nuno.png・fx midori）。最後の案内ページだけ。
NUNO = '/mnt/project-files/reel-research/hon1207/nuno.png'
grade = {"gain": [1.3, 0.95, 0.7], "bright": 0.62, "sat": 0.85, "con": 1.1}
I = {"cover": NUNO, "scene": f"{W}/sc-last.png", "board": [279, 857, 553, 1419], "pagebox": [284, 829, 563, 1409], "pic": [187, 357, 192, 412], "inset": 30, "push": 0.8,
     "rule": 172, "hook_end": 0, "hook": [], "fx": "midori", "tag": "o",
     "fxp": {"plate": [564, 1237, 22], "logo": [564, 928, 300], "erase": [504, 819, 624, 1039, 190], "glints": [[569, 793], [494, 898], [669, 993]]},
     "hook_scale": 1.1, "mv": "kirameki", "grade": grade, "beam_col": [150, 115, 80], "dust_col": [255, 235, 210],
     "plate_fill": [255, 238, 200, 245], "plate_shadow": [20, 10, 0, 160], "motes": 0, "dust": 0, "spk": 0}
# 逆再生で使う：前から見て 0.8〜2.2秒で本が開き、ED-2.2〜ED で絵へ入る → 逆にすると「最後のカット→引いて案内ページ→本が閉じる」
I.update(dur=3.4, open=[-3.0, -2.0], dive=[1.2, 3.4])  # 12/16 夜の見直し：本は開いたまま・逆にした最初の2.2秒で絵から案内へ引き、あとは大きいまま止める（閉じない）
I.update(logo=f'{R}/tools/muse_reel/a/' + ('logo_k.png' if r in ('yn', 'md', 'km', 'tt') else 'logo_kanto.png'), plate_t={'yn': '亀岡', 'ar': '横浜', 'md': '大阪', 'yf': '代々木', 'km': '神戸', 'od': 'お台場', 'tt': '万博公園', 'hr': '榛名湖'}[r])
if r == 'yn':
    top = [[62, "夢ナリエ", 34, 235], [108, "竹林の光の龍", 40, 240], [146, "KAMEOKA YUMENARIE 2026", 18, 200]]
    L = ["12月26日（土）まで・雨天中止", "17:00〜21:00（受付20:30まで）", "中学生以上1,000円", "5歳〜小学生500円・4歳以下無料", "ペット同伴OK", "JR亀岡駅南口③から40系統 約30分", "猪倉で降りて歩いて5分", "帰りの最終 平日19:30・土休日19:32"]
elif r == 'md':
    top = [[62, "御堂筋の光", 34, 235], [108, "4kmの光の道", 40, 240], [146, "MIDOSUJI ILLUMINATION 2026", 18, 200]]
    L = ["12月31日（木）まで", "17時ごろ〜25時（翌1時）", "阪神前〜難波西口 約4km", "北御堂デジタルアート 〜23時", "梅田〜なんばの地下鉄駅から", "大阪・光の饗宴2026"]
elif r == 'km':
    top = [[62, "神戸メリケンクリスマス", 34, 235], [108, "港のドローンと花火", 40, 240], [146, "KOBE MERIKEN CHRISTMAS 2026", 18, 200]]
    L = ["12月19日（土）〜25日（金）", "16:00〜21:00・入場無料", "19日 ドローン17:30・20:00", "19日 花火17:45ごろ（約5分）", "25日も 19:45ドローンのあと花火", "JR・阪神 元町駅から徒歩約10分", "天気で中止・変更あり"]
elif r == 'od':
    top = [[62, "お台場の音楽花火", 34, 235], [108, "海の噴水と花火", 40, 240], [146, "ODAIBA RAINBOW FIREWORKS", 18, 200]]
    L = ["12月19日（土）19:00〜 約5分", "音楽花火（約1,300発）＋シャワー噴水", "その前 18:40〜 噴水ショー", "お台場海浜公園・無料", "ゆりかもめ台場駅 徒歩約3分", "りんかい線 東京テレポート駅 徒歩約10分", "荒天は中止"]
elif r == 'tt':
    top = [[62, "太陽の塔のマッピング", 34, 235], [108, "ふたつの万博をつなぐ光", 40, 240], [146, "TOWER OF THE SUN MAPPING", 18, 200]]
    L = ["12月20日（日）17:00〜21:00", "最終入園20:30・約15分おきに投影（予定）", "次は 12/25〜30", "観覧無料（入園料 高校生以上450円・中学生以下無料）", "16:30以降は 中央口・日本庭園前ゲートから", "万博記念公園駅から中央口 徒歩約5分", "変更・中止のことあり"]
elif r == 'hr':
    top = [[62, "榛名湖の花火とイルミ", 34, 235], [108, "湖の間近で上がる花火", 40, 240], [146, "LAKE HARUNA WINTER FEST", 18, 200]]
    L = ["12月20日（日）20:00〜 約10分", "花火は 12/19・20・25・26", "イルミ 12/19〜26 17:00〜21:00", "会場 榛名湖南側商店街周辺", "花火の日 17〜21時 一部通行止め", "冬用タイヤ・チェーンを", "荒天で変更・中止あり"]
elif r == 'yf':
    top = [[62, "代々木の光の森", 34, 235], [108, "森を歩く1.8km", 40, 240], [146, "YOYOGI FOREST OF LIGHTS", 18, 200]]
    L = ["2027年1月11日（月・祝）まで", "17:30〜 最終入場21時・22時閉場", "会場の当日券なし・空きは当日もネット", "大人 平日3,200円・土日祝3,800円", "12/23〜25は大人4,600円", "中高生1,600円〜・小学生800円〜", "未就学児は有料券の大人1人に2名無料", "JR原宿駅から徒歩約3分"]
else:
    top = [[62, "アートリンク", 34, 235], [108, "赤レンガのスケート", 40, 240], [146, "ART RINK IN AKARENGA 2026", 18, 200]]
    L = ["2/14まで（1/13休み）・手袋必須", "12月 平日13〜21時・土日11〜21時", "12/19〜25は11〜22時", "12/28〜1/3は11〜19時", "1/4から 平日13〜19時・土日11〜20時", "大人2,000円・1/4から1,700円", "3歳〜高校生1,200円（貸靴つき）", "馬車道駅・日本大通り駅から徒歩約6分"]
sp_ = 330 // (len(L) - 1); fz = 30 if len(L) <= 6 else 28 if len(L) == 7 else 26  # 12/16 夜：字を大きく（絵を縮めて字を上へ）
I['page'] = top + [[470 + i * sp_, t, fz + (2 if i == 0 else 0), 240 if i == 0 else 232] for i, t in enumerate(L)]
json.dump(I, open(W + '/end.json', 'w'), ensure_ascii=False)
TQ = float(os.environ.get('OUT_Q', '1.0'))  # 12/17 夜の見直し2：案内へ引く所を速く（0.45＝約1秒）→ 全文が読める時間を長く
open(W + '/outro.sh', 'w').write(f"ffmpeg -v error -y -i {W}/end-fwd.mp4 -vf 'reverse,trim=0:2.2,setpts=(PTS-STARTPTS)*{TQ},tpad=stop_mode=clone:stop_duration={ED - 2.2*TQ + 0.5:.2f}' -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p {W}/outro.mp4\n")
tot = sum(s['d'] for s in segs) - 0.8
print(r, 'cuts', [s['d'] for s in segs], 'total', round(tot, 1), 'missing:', miss)
