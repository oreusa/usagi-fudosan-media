# mk20.py : 12/20 榛名湖の花火の打ち上げ表（間近の桟橋から斜めに上がるスターマイン）→ H/fw/cfg.json
import json, os, numpy as np
H = os.environ.get('H', '/tmp/h20'); rng = np.random.default_rng(20)
C = {}
def mine_fan(t0, lx, ly, n, dt, apex, spread, R, cols, alt=True):
    out = []
    for i in range(n):
        side = (1 if i % 2 else -1) if alt else (i / max(n - 1, 1) * 2 - 1)
        x = lx + side * spread * (0.4 + 0.6 * rng.random()) if alt else lx + side * spread
        out.append([round(t0 + i * dt, 3), round(float(x)), round(float(apex + rng.uniform(-60, 60))), R, 'mine', cols[i % len(cols)], None, lx, ly])
    return out
# hr-01：湖の上・榛名富士の手前。最初から打ち上げの最中（pre）・扇のスターマイン→大きい菊と牡丹→金の柳
s = []
s += mine_fan(0.0, 540, 975, 8, 0.11, 560, 380, 210, ['gold', 'silver', 'red', 'green'])
s += [[0.9, 330, 420, 300, 'chrys', 'gold', 'white', 540, 975], [1.2, 760, 380, 320, 'peony', 'pink', 'purple', 540, 975]]
s += mine_fan(1.9, 540, 975, 8, 0.1, 600, 420, 200, ['blue', 'silver', 'gold'], alt=False)
s += [[2.7, 540, 330, 380, 'willow', 'gold', 'gold', 540, 975], [3.3, 300, 480, 260, 'crackle', 'silver', 'white', 540, 975], [3.5, 800, 470, 260, 'double', 'red', 'gold', 540, 975]]
C['hr-01'] = dict(hz=975, wb=1620, depth='hr-01', shells=s, pre=1.4, dnear=0.62, lowcut=1000, amb=[1.0, 0.95, 0.9])
# hr-06：桟橋の先から斜めに・すぐ目の前（大きく）
s = mine_fan(0.0, 460, 1470, 12, 0.13, 760, 460, 220, ['gold', 'red', 'silver', 'green', 'blue'])
s += [[1.0, 300, 520, 380, 'peony', 'red', 'gold', 460, 1470], [1.35, 680, 480, 400, 'chrys', 'silver', 'blue', 460, 1470]]
s += mine_fan(2.1, 460, 1470, 10, 0.09, 700, 520, 200, ['gold', 'white'], alt=False)
s += [[2.9, 460, 420, 460, 'willow', 'gold', 'gold', 460, 1470]]
C['hr-06'] = dict(hz=1440, wb=1700, depth='hr-06', shells=s, pre=1.2, dnear=0.7, lowcut=1445, nowat=[[0, 1480, 1080, 1920]], amb=[1.0, 0.95, 0.9])
# hr-07：見上げる人たちの先・大玉の連打で人と水面が照らされる
s = [[0.0, 380, 520, 330, 'peony', 'gold', 'red', 330, 1100], [0.35, 700, 460, 360, 'chrys', 'white', 'gold', 330, 1100]]
s += mine_fan(0.8, 330, 1100, 9, 0.12, 640, 420, 170, ['red', 'gold', 'blue'])
s += [[1.7, 520, 380, 420, 'willow', 'gold', 'gold', 330, 1100], [2.3, 280, 560, 300, 'crackle', 'silver', 'white', 330, 1100]]
C['hr-07'] = dict(hz=1100, wb=1320, depth='hr-07', shells=s, pre=1.6, dnear=0.6, lowcut=1105, nowat=[[480, 1150, 1080, 1920]], amb=[1.25, 1.15, 1.05])
os.makedirs(f'{H}/fw', exist_ok=True); json.dump(C, open(f'{H}/fw/cfg.json', 'w'), ensure_ascii=False, indent=1); print({k: len(v['shells']) for k, v in C.items()})
