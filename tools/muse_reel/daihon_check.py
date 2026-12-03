# daihon_check.py <conte.md>  魔導書リールの台本（表）を夜へ出す前に点検する。×が1つでもあれば出さない。
# 表の形：| # | 場所（歩く順） | 撮り方 | 声 |   撮り方＝歩く／★（止め）／▲（見上げ）
# 12/3 owner「台本ミス」（京都駅 タワー5回・大階段4回、赤レンガ ツリー6回、止め6〜7本）から作った。
import re, sys, collections
md = open(sys.argv[1]).read()
blocks = re.split(r'^## ', md, flags=re.M)[1:]
bad = 0
# 12/3 14:10 夜の指摘「大階段が0分に変わる・空中径路も同じ色・ぬい撮りは大階段」は公式に無かった（ツリーの事だった）。
# 事実は公式で確かめた事だけ言う：表の前に「公式で確かめた」の行と https の公式URLが無ければ出さない。
head = re.split(r'^## ', md, flags=re.M)[0]
if '公式で確かめた' not in head or 'https://' not in head:
    print('× 表の前に「公式で確かめた（日付）：確かめた事実」と公式URLを書く（無い事実は声に入れない）'); bad += 1
# 12/3 17:55 owner「殺風景」「人倍速みたい」：人を全部消し・通るだけの場所（廊下・エスカレーター）を入れたのが原因。
# → 人は出す（遠く・後ろ姿・ゆっくり）・通るだけの場所は出さない・にぎわい（人のいるカット）を4本以上。
NG = ['行列', '人ごみ', '看板', 'ロゴ', '文字', 'ズーム', '寄る', '回転', 'エスカレーター', '通路', '廊下', 'コンコース', '改札']
for b in blocks:
    title = b.splitlines()[0]
    rows = re.findall(r'^\| (\d+) \| (.+?) \| (.+?) \| (.+?) \|$', b, re.M)
    out = []
    if len(rows) != 12: out.append(f'× カットが{len(rows)}本（12本にする）')
    places = [r[1] for r in rows]
    dup = [p for p, c in collections.Counter(places).items() if c > 1]
    if dup: out.append(f'× 同じ場所が2回：{dup}')
    st = sum(1 for r in rows if r[2].startswith('★'))
    if st > 2: out.append(f'× 止め★が{st}本（2本まで）')
    hito = [n for n, p, c, v in rows if '人' in p]
    if len(hito) < 4: out.append(f'× 人のいるカットが{len(hito)}本（殺風景になる・4本以上）')
    for n, p, c, v in rows:
        if '人' in p and not ('後ろ姿' in p or '遠く' in p): out.append(f'× {n} の人は「遠く」か「後ろ姿」と書く（顔と手は崩れる）')
        if len(v) > 30: out.append(f'× {n} の声が{len(v)}字（30字まで）：{v}')
        for w in NG:
            if w in p: out.append(f'× {n} の場所に「{w}」')
    # 12/3 21:49 owner「京都の最後（違う色）は内容薄い・赤レンガは最後の方画像ばかり」
    # → 11・12 は止め★にしない。12 の声に新しい中身（数・時刻）を入れる。
    last = [r for r in rows if r[0] in ('11', '12')]
    for n, p, c, v in last:
        if c.startswith('★'): out.append(f'× {n} が止め★（最後の2本は歩く）')
    if last and not re.search(r'[0-9０-９]', last[-1][3]):
        out.append('× 12 の声に数や時刻が無い（最後が気分だけで薄くなる・持ち帰れる1つを）')
    # 主役の言葉（場所の欄で3回をこえる名詞）
    words = collections.Counter(w for p in places for w in set(re.findall(r'(ツリー|タワー|大階段|階段|観覧車|噴水|教会|城|塔)', p)))
    for w, c in words.items():
        if c > 3: out.append(f'× 「{w}」が場所の欄に{c}回（3回まで）')
    print(f'■ {title}'); print('\n'.join(out) if out else '○ 通った')
    bad += len(out)
sys.exit(1 if bad else 0)
