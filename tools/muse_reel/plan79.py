# plan79.py <作業dir W> <声dir> [目標秒=79]  12/3 owner「1分19秒で終わるように」
# 12カットの長さ STEP を選び、spec.json の d と fitend の案内ページを合わせて、全体を目標秒に近づける。STEP を出す（mix13/fitend に env STEP で渡す）。
import json, sys, subprocess, os
W, V = sys.argv[1], sys.argv[2]; goal = float(sys.argv[3]) if len(sys.argv) > 3 else 79.0; D = os.path.dirname(os.path.abspath(__file__))
best = None
for i in range(0, 81):
    T = round(5.4 - i * 0.01, 2)
    S = json.load(open(f'{W}/spec.json'))
    for s in S['segs'][1:-1]: s['d'] = round(T + 0.8, 2)
    json.dump(S, open(f'{W}/spec.json', 'w'), ensure_ascii=False)
    subprocess.run(['python3', f'{D}/fitend.py', W, V], env={**os.environ, 'STEP': str(T)}, capture_output=True)
    S = json.load(open(f'{W}/spec.json')); segs = S['segs']
    tot = sum(s['d'] for s in segs) - 0.8 * (len(segs) - 1)
    if best is None or abs(tot - goal) < abs(best[1] - goal): best = (T, tot)
T = best[0]
S = json.load(open(f'{W}/spec.json'))
for s in S['segs'][1:-1]: s['d'] = round(T + 0.8, 2)
json.dump(S, open(f'{W}/spec.json', 'w'), ensure_ascii=False)
subprocess.run(['python3', f'{D}/fitend.py', W, V], env={**os.environ, 'STEP': str(T)})
print(f'STEP={T} total≈{best[1]:.2f}')
