import json
def seq(xs, ts, aps, Rs, types):
    return [[t, x, a, R, ty[0], ty[1]] + ([ty[2]] if len(ty) > 2 else []) for t, x, a, R, ty in zip(ts, xs, aps, Rs, types)]
C = {}
C['od-01'] = dict(depth='od-01c', hz=1330, wb=1700, pre=1.3, amb=[1.0, 0.95, 1.05], seed=11, shells=seq(
    [520, 260, 800, 420, 680, 180, 560, 880, 340, 620],
    [0.0, 0.35, 0.7, 1.3, 1.7, 2.2, 2.6, 3.1, 3.6, 4.1],
    [520, 700, 620, 440, 760, 600, 380, 560, 680, 480],
    [300, 210, 240, 330, 200, 230, 320, 220, 240, 300],
    [('chrys', 'gold'), ('peony', 'pink', 'purple'), ('double', 'blue', 'silver'), ('willow', 'gold'), ('peony', 'red', 'gold'),
     ('chrys', 'green', 'gold'), ('chrys', 'white', 'gold'), ('crackle', 'silver'), ('peony', 'purple', 'pink'), ('willow', 'gold')]))
C['od-05'] = dict(depth='od-05c', hz=1190, wb=1650, pre=1.2, seed=15, nowat=[[0, 1330, 1080, 1450]], shells=seq(
    [540, 300, 780, 460, 660, 240, 840],
    [0.0, 0.5, 1.0, 1.6, 2.2, 2.8, 3.3],
    [420, 560, 500, 340, 600, 480, 420],
    [290, 200, 220, 310, 210, 220, 240],
    [('chrys', 'white', 'gold'), ('peony', 'blue', 'silver'), ('peony', 'pink'), ('willow', 'gold'), ('double', 'red', 'gold'), ('peony', 'purple', 'pink'), ('crackle', 'silver')]))
C['od-06'] = dict(depth='od-06c', hz=1160, wb=1420, pre=2.0, seed=16, shells=seq(
    [200, 880, 540, 360, 720, 140, 940, 540],
    [0.0, 0.0, 0.5, 1.1, 1.1, 1.8, 1.8, 2.5],
    [620, 620, 480, 560, 560, 680, 680, 420],
    [190, 190, 280, 210, 210, 180, 180, 320],
    [('peony', 'red', 'gold'), ('peony', 'red', 'gold'), ('chrys', 'gold'), ('peony', 'blue', 'silver'), ('peony', 'blue', 'silver'),
     ('chrys', 'green', 'gold'), ('chrys', 'green', 'gold'), ('willow', 'gold')]))
C['od-07'] = dict(depth='od-07wc', hz=990, wb=1150, pre=1.1, seed=17, shells=seq(
    [720, 520, 820, 640],
    [0.0, 0.9, 1.7, 2.6],
    [380, 330, 300, 360],
    [230, 180, 170, 250],
    [('peony', 'pink', 'gold'), ('chrys', 'gold'), ('peony', 'blue', 'silver'), ('willow', 'gold')]))
C['km-06'] = dict(depth='km-06c', hz=1175, wb=1640, pre=1.2, seed=26, amb=[1.0, 0.95, 0.9], nowat=[[560, 1380, 900, 1920]], shells=seq(
    [380, 200, 560, 300, 460, 160, 600, 360],
    [0.0, 0.4, 0.8, 1.4, 1.9, 2.5, 3.0, 3.5],
    [520, 680, 600, 440, 700, 560, 480, 620],
    [240, 180, 190, 270, 180, 190, 200, 250],
    [('chrys', 'gold'), ('peony', 'red', 'pink'), ('double', 'blue', 'silver'), ('willow', 'gold'), ('peony', 'pink', 'purple'),
     ('willow', 'gold'), ('crackle', 'silver'), ('chrys', 'red', 'gold')]))
C['km-01'] = dict(depth='km-01c', hz=1000, wb=1500, nowat=[[0, 1000, 1080, 1290]], dc=[640, 470, 300], shapes=['snow', 'star'], seed=21)
C['km-05'] = dict(depth='km-05c', hz=955, wb=1560, dc=[560, 520, 300], shapes=['tree', 'heart'], seed=25)
json.dump(C, open('/tmp/h19/fw/cfg.json', 'w'))
