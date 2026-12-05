# tapall の4つの結果（k-sp k-pc t-sp t-pc）を1枚の表に（✕ だけ）
import json,sys,os,glob
d=sys.argv[1];print('# HPを全部押した結果\n')
for f in sorted(glob.glob(d+'/*.json')):
    rows=json.load(open(f));nm=os.path.basename(f)[:-5];x=[]
    for r in rows:
        p=[]
        if r.get('st')!=200:p.append(f"開けない {r.get('st')}")
        if r.get('er'):p.append('エラー '+' / '.join(r['er'])[:120])
        if r.get('bad'):p.append('読めない物 '+' / '.join(r['bad'])[:120])
        if (r.get('over') or 0)>2:p.append(f"横ずれ {r['over']}px")
        if r.get('broken'):p.append('壊れた絵 '+str(len(r['broken'])))
        if r.get('hid'):p.append('隠れて押せない '+' / '.join(r['hid'][:3]))
        if r.get('near'):p.append('重なって押し間違える '+' / '.join(r['near'][:3]))
        pf=r.get('perf') or {}
        if pf.get('cls',0)>0.1:p.append(f"表示がずれる CLS {pf['cls']}")
        if pf.get('long',0)>600:p.append(f"重い処理 {pf['long']}ms")
        if pf.get('lcp',0)>4000:p.append(f"開くのが遅い LCP {pf['lcp']}ms")
        pt=r.get('parts') or {}
        if r.get('st')==200 and not (pt.get('top') and pt.get('bar') and pt.get('menu') and pt.get('foot')):p.append('そろっていない '+','.join(k for k in ('top','bar','menu','foot') if not pt.get(k)))
        for c in r.get('clicks',[]):p.append('押す「'+c['t']+'」 '+' / '.join(c['bad'])[:120])
        if p:x.append((r['u'],p))
    n=len(rows);print(f"## {nm}（{n}ページ・✕ {len(x)}）\n")
    for u,p in x:
        print(f"- {u}");[print(f"  - {y}") for y in p]
    print()
