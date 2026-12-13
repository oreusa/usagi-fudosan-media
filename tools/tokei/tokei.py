#!/usr/bin/env python3
"""時計の代わり（12/11 月）。GitHub の予定（cron）は、この2つのリポジトリでは1日1〜2回しか来ない・半日おくれる
（book 30分おき→1日2回、ig-post-reel 毎時→1日1.5回、ikiteru・jougen は0回）。そこで、この機械が約5時間半のあいだ
1分ごとに「いま来るはずの workflow」を自分で流す。終わる時に自分をもう一度流すので、切れずに続く。
・流すのは、cron を持ち workflow_dispatch もある workflow だけ（入力は既定のまま＝予定の回と同じ動き）。
・同じ workflow がすぐ前に動いていれば流さない（二重に動かさない）。
環境: GH_TOKEN（actions: write）・GITHUB_REPOSITORY。 TOKEI_MIN=何分回るか（既定 330）。TOKEI_DRY=1 で流さず表示だけ。"""
import os, re, glob, json, time, datetime, subprocess, urllib.request
REPO = os.environ.get("GITHUB_REPOSITORY", ""); TOK = os.environ.get("GH_TOKEN", ""); DRY = os.environ.get("TOKEI_DRY") == "1"
SELF = "tokei.yml"
# 12/13 ig-post-reel も流す（GitHub の定時が 12/12 11:08Z から来ず 12/13 朝の関西リールが出なかった。列を1つにしたので2本出ない）。流さない物：page（月の毎時の回が page_go.sh で流す）・newbiz（12/10 に止めた事業）
SKIP = set((os.environ.get("TOKEI_SKIP") or "page.yml,newbiz.yml").split(","))
def api(method, path, body=None):
    req = urllib.request.Request("https://api.github.com/repos/" + REPO + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": "Bearer " + TOK, "Accept": "application/vnd.github+json", "User-Agent": "tokei"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            t = r.read().decode(); return r.status, (json.loads(t) if t else {})
    except Exception as e:
        return getattr(e, "code", 0), {"err": str(e)[:120]}
def field(x, lo, hi):
    out = set()
    for part in x.split(","):
        step = 1
        if "/" in part: part, s = part.split("/"); step = int(s)
        if part == "*": a, b = lo, hi
        elif "-" in part: a, b = map(int, part.split("-"))
        else: a = b = int(part)
        out.update(range(a, b + 1, step))
    return out
def parse(expr):
    f = expr.split()
    if len(f) != 5: return None
    try: return (field(f[0], 0, 59), field(f[1], 0, 23), field(f[2], 1, 31), field(f[3], 1, 12), {d % 7 for d in field(f[4], 0, 7)}, f[2] == "*", f[4] == "*")
    except Exception: return None
def hit(c, t):
    mi, ho, dom, mon, dow, domany, dowany = c
    if t.minute not in mi or t.hour not in ho or t.month not in mon: return False
    d1 = t.day in dom; d2 = ((t.weekday() + 1) % 7) in dow
    return (d1 and d2) if (domany or dowany) else (d1 or d2)
def per_day(c): return len(c[0]) * len(c[1]) * (len(c[4]) / 7 if not c[6] else 1) * (len(c[2]) / 31 if not c[5] else 1)
W = {}
for wf in sorted(glob.glob(".github/workflows/*.yml")):
    s = open(wf, encoding="utf-8").read(); name = os.path.basename(wf)
    if name == SELF or name in SKIP or "workflow_dispatch" not in s: continue
    cs = [parse(x) for x in re.findall(r"^\s*-\s*cron:\s*[\"']([^\"']+)[\"']", s, re.M)]; cs = [c for c in cs if c]
    if cs: W[name] = (cs, 24 * 60 / max(sum(per_day(c) for c in cs), 0.01))   # (cron, 周期の分)
print("見る workflow:", ", ".join(f"{n}({p:.0f}分)" for n, (c, p) in W.items()), flush=True)
def recent(name, minutes):
    st, j = api("GET", f"/actions/workflows/{name}/runs?per_page=1")
    try: t = datetime.datetime.fromisoformat(j["workflow_runs"][0]["created_at"].replace("Z", "+00:00"))
    except Exception: return False
    return (datetime.datetime.now(datetime.timezone.utc) - t).total_seconds() < minutes * 60
end = time.time() + int(os.environ.get("TOKEI_MIN", "330")) * 60
last = datetime.datetime.now(datetime.timezone.utc).replace(second=0, microsecond=0) - datetime.timedelta(minutes=1)
n = 0
while time.time() < end:
    now = datetime.datetime.now(datetime.timezone.utc).replace(second=0, microsecond=0)
    due = set(); t = last + datetime.timedelta(minutes=1)
    while t <= now:
        for name, (cs, p) in W.items():
            if any(hit(c, t) for c in cs): due.add(name)
        t += datetime.timedelta(minutes=1)
    last = now
    for name in sorted(due):
        p = W[name][1]; guard = max(4, min(p * 0.4, 360))
        if recent(name, guard): print(now.strftime("%H:%M"), "飛ばす（すぐ前に動いた）", name, flush=True); continue
        if DRY: print(now.strftime("%H:%M"), "流すはず", name, flush=True); continue
        st, j = api("POST", f"/actions/workflows/{name}/dispatches", {"ref": "main"})
        n += 1; print(now.strftime("%H:%M"), "流した" if st == 204 else f"流せなかった {st} {j}", name, flush=True)
    if os.environ.get("TOKEI_ONCE") == "1": break
    time.sleep(max(5, 60 - datetime.datetime.now().second))
print("流した数:", n)
if not DRY and os.environ.get("TOKEI_ONCE") != "1":
    st, j = api("POST", f"/actions/workflows/{SELF}/dispatches", {"ref": "main"}); print("次の自分:", st)
