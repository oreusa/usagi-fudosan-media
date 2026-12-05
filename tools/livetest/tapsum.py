# tapall の4つの結果（k-sp k-pc t-sp t-pc）を1枚の表に（✕ だけ）
import json,sys,os,glob,re
d=sys.argv[1];print('# HPを全部押した結果\n')
import statistics as S
def med(rows,k):
    v=[(r.get('perf') or {}).get(k) for r in rows if r.get('st')==200 and (r.get('perf') or {}).get(k) is not None];return round(S.median(v),3) if v else '-'
allr={os.path.basename(f)[:-5]:json.load(open(f)) for f in glob.glob(d+'/*.json') if re.match(r'[ktc]-(sp|pc)\.json$',os.path.basename(f))}
if any(k.startswith('c-') for k in allr):
    print('## 動きの速さを他社とくらべる（真ん中の値・小さいほど良い）\n\n| | 開く(ms) | LCP(ms) | 表示のずれ CLS | 重い処理(ms) |\n|---|---|---|---|---|')
    for k in sorted(allr):
        rr=allr[k];print(f"| {k} | {med([dict(r,perf=dict(r.get('perf') or {},load=r.get('load'))) for r in rr],'load')} | {med(rr,'lcp')} | {med(rr,'cls')} | {med(rr,'long')} |")
    print()
for f in sorted(glob.glob(d+'/*.json')):
    if not re.match(r'[kt]-(sp|pc)\.json$',os.path.basename(f)):continue  # 12/6 よその成果物（report.json）が混じると止まっていた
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
