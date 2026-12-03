# fitend.py <作業dir W> <声dir>  （12/2 owner「最後本が閉じるまでに説明終わりたい」）
# 声13文の終わり＋0.8秒 が「本が閉じ始める時刻」より後なら、案内ページを見せる時間をその分のばす。
# end.json の dur・dive と spec.json の最後の d をのばす（何度回しても同じ結果：base_* に元の値を残す）。
import json, sys, wave, math
W, V = sys.argv[1], sys.argv[2]; X = 0.8; PAD = 0.8
E = json.load(open(f'{W}/end.json')); S = json.load(open(f'{W}/spec.json')); segs = S['segs']
E.setdefault('base_dur', E['dur']); E.setdefault('base_dive', E['dive']); segs[-1].setdefault('base_d', segs[-1]['d'])
import os; T = float(os.environ.get("STEP", "5.1")); want = [4.6] + [7.2 + T * k + 0.4 for k in range(1, 12)] + [7.2 + T * 12 + 1.0]; end = 0
for i, w in enumerate(want):
    f = wave.open(f'{V}/20-{i:02d}.wav'); d = f.getnframes() / f.getframerate(); s = max(w, end + 0.25); end = s + d
t = segs[0]['d']
for sg in segs[1:-1]:
    t = (t if sg.get('cut') else t - X) + sg['d']
last0 = t if segs[-1].get('cut') else t - X
close0 = last0 + (E['base_dur'] - E['open'][1])
ext = max(0.0, math.ceil((end + PAD - close0) * 10) / 10)
E['dur'] = round(E['base_dur'] + ext, 2); E['dive'] = [round(x + ext, 2) for x in E['base_dive']]
segs[-1]['d'] = round(segs[-1]['base_d'] + ext, 2)
json.dump(E, open(f'{W}/end.json', 'w'), ensure_ascii=False); json.dump(S, open(f'{W}/spec.json', 'w'), ensure_ascii=False)
print(f'voice_end {end:.2f} close_was {close0:.2f} extend {ext:.1f} -> close {close0+ext:.2f}')
