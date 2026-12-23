"""judge.py <scores_dir> [--step 03000] [--md out.md]

Reads the two scorer logs (k343.log from levelling/known_row_eval.py, a211.log from levelling/reference_map_eval.py) and
applies the rules frozen in run/rot/PREREG.md. Nothing here chooses a threshold or a checkpoint: W and Bk are the share
of pixels at 128 or more inside the known ink on the written face (reverse layer order) and on the blank face (forward).
Prints the table, each test with its numbers, and the verdict. It reads numbers only; it looks at no picture."""
import os, re, sys
d = sys.argv[1]; step = sys.argv[sys.argv.index('--step') + 1] if '--step' in sys.argv else '03000'
md = sys.argv[sys.argv.index('--md') + 1] if '--md' in sys.argv else None
R = {}   # (text, model, angle, side) -> dict
ANG = dict(lvx=0, m15=15, m30=30, m45=45, t00=0, t15=15, t30=30, t45=45)
for line in open(os.path.join(d, 'k343.log')):
    g = re.search(r">=128 in/band ([\d.]+)/([\d.]+)\s+>=170 in/band ([\d.]+)/([\d.]+)\s+>=200 in ([\d.]+)\s+auc ([\d.]+)\s+k343_L5_(\w+?)__(\w+)__d\+0(_reverse)?\.tif", line)
    if g: R[('0343', g.group(8), ANG[g.group(7)], 'W' if g.group(9) else 'B')] = dict(s128=float(g.group(1)), band=float(g.group(2)), s170=float(g.group(3)), s200=float(g.group(5)), auc=float(g.group(6)))
for line in open(os.path.join(d, 'a211.log')):
    g = re.search(r"a211_(t\d\d)__(\w+)__d\+0(_reverse)?\.tif\s+r ([+-][\d.]+)\s+>=128 ink/blank ([\d.]+)/([\d.]+)\s+>=170 ([\d.]+)/([\d.]+)\s+>=200 ink ([\d.]+)\s+auc ([\d.]+)", line)
    if g: R[('0211', g.group(2), ANG[g.group(1)], 'W' if g.group(3) else 'B')] = dict(s128=float(g.group(5)), band=float(g.group(6)), s170=float(g.group(7)), s200=float(g.group(9)), auc=float(g.group(10)), r=float(g.group(4)))
models = dict(base='base', b43='b43', ctl=f'ctls{step}', rot=f'rots{step}')
if '--arms' in sys.argv: models.update(dict(x.split('=') for x in sys.argv[sys.argv.index('--arms') + 1].split(',')))   # e.g. --arms ctl=ctlbs03000,rot=rotbs03000
A = [0, 15, 30, 45]; T = ['0343', '0211']; out = []
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); out.append(s)
def v(t, m, a, side, k='s128'):
    x = R.get((t, models[m], a, side)); return None if x is None else 100 * x[k]
miss = [(t, m, a, s) for t in T for m in models for a in A for s in 'WB' if v(t, m, a, s) is None]
P(f"rows read {len(R)}; expected {len(T) * len(models) * len(A) * 2}; missing {miss if miss else 'none'}")
f = lambda x: '   -' if x is None else f"{x:5.1f}"
for t in T:
    P(f"\nPHerc{t}  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)")
    P("| model | " + " | ".join(f"W {a}° | Bk {a}°" for a in A) + " |"); P("|---|" + "---|" * (2 * len(A)))
    for m in models: P(f"| {m} | " + " | ".join(f"{f(v(t, m, a, 'W'))} | {f(v(t, m, a, 'B'))}" for a in A) + " |")
    P(f"\nPHerc{t}  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink")
    P("| model | " + " | ".join(f"out {a}° | 170+ {a}° | 200+ {a}°" for a in A) + " |"); P("|---|" + "---|" * (3 * len(A)))
    for m in models: P(f"| {m} | " + " | ".join(f"{f(v(t, m, a, 'W', 'band'))} | {f(v(t, m, a, 'W', 's170'))} | {f(v(t, m, a, 'W', 's200'))}" for a in A) + " |")
if miss: sys.exit("incomplete: no verdict")
P("\nSeed noise floor: |base (seed 42) - b43 (seed 43)|, points")
floor = {}
for t in T:
    dW = [abs(v(t, 'base', a, 'W') - v(t, 'b43', a, 'W')) for a in A]; dB = [abs(v(t, 'base', a, 'B') - v(t, 'b43', a, 'B')) for a in A]
    floor[t] = dict(W=max(dW), B=max(dB)); P(f"  PHerc{t}  W: " + ", ".join(f"{x:.1f}" for x in dW) + f" (max {max(dW):.1f})   Bk: " + ", ".join(f"{x:.1f}" for x in dB) + f" (max {max(dB):.1f})")
P("\nDoes ctl still show the failure? (ctl Bk at 30° at least 2 x its level value)")
ctl_fail = {}
for t in T:
    ctl_fail[t] = v(t, 'ctl', 30, 'B') >= 2 * v(t, 'ctl', 0, 'B'); P(f"  PHerc{t}  ctl Bk 30° {v(t, 'ctl', 30, 'B'):.1f} vs 2 x level {2 * v(t, 'ctl', 0, 'B'):.1f}: {'yes' if ctl_fail[t] else 'NO'}")
res = {}
P("\nP1 false ink when tilted: rot Bk <= half of ctl Bk at 30° and 45°")
for t in T:
    for a in (30, 45):
        ok = v(t, 'rot', a, 'B') <= 0.5 * v(t, 'ctl', a, 'B'); res[('P1', t, a)] = ok
        gap = v(t, 'ctl', a, 'B') - v(t, 'rot', a, 'B')
        P(f"  PHerc{t} {a}°: rot {v(t, 'rot', a, 'B'):.1f} vs ctl {v(t, 'ctl', a, 'B'):.1f} (half = {0.5 * v(t, 'ctl', a, 'B'):.1f}) {'PASS' if ok else 'FAIL'}; gap {gap:+.1f} points, seed floor {floor[t]['B']:.1f}")
P("P2 tilt no longer matters: rot Bk at 30°/45° <= 2 x own level Bk + 2 points")
for t in T:
    for a in (30, 45):
        lim = 2 * v(t, 'rot', 0, 'B') + 2; ok = v(t, 'rot', a, 'B') <= lim; res[('P2', t, a)] = ok; P(f"  PHerc{t} {a}°: rot {v(t, 'rot', a, 'B'):.1f} vs limit {lim:.1f} {'PASS' if ok else 'FAIL'}")
P("G1 no harm when level: rot W(0) >= 0.8 x ctl W(0), and rot Bk(0) <= ctl Bk(0) + 2 points")
for t in T:
    ok = v(t, 'rot', 0, 'W') >= 0.8 * v(t, 'ctl', 0, 'W') and v(t, 'rot', 0, 'B') <= v(t, 'ctl', 0, 'B') + 2; res[('G1', t)] = ok
    P(f"  PHerc{t}: W rot {v(t, 'rot', 0, 'W'):.1f} vs 0.8 x ctl {0.8 * v(t, 'ctl', 0, 'W'):.1f}; Bk rot {v(t, 'rot', 0, 'B'):.1f} vs ctl + 2 = {v(t, 'ctl', 0, 'B') + 2:.1f} {'PASS' if ok else 'FAIL'}")
P("G2 the written face is still read: rot (W - Bk) at 30°/45° >= 0.8 x own level (W - Bk)")
for t in T:
    for a in (30, 45):
        lv = v(t, 'rot', 0, 'W') - v(t, 'rot', 0, 'B'); x = v(t, 'rot', a, 'W') - v(t, 'rot', a, 'B'); ok = x >= 0.8 * lv; res[('G2', t, a)] = ok; P(f"  PHerc{t} {a}°: {x:.1f} vs 0.8 x {lv:.1f} = {0.8 * lv:.1f} {'PASS' if ok else 'FAIL'}")
p1 = {t: [res[('P1', t, a)] for a in (30, 45)] for t in T}; allp1 = all(all(x) for x in p1.values()); anyp1 = any(any(x) for x in p1.values()); g1 = all(res[('G1', t)] for t in T)
if not all(ctl_fail.values()): verdict = "NO CLAIM FOR ROTATION on " + ", ".join('PHerc' + t for t in T if not ctl_fail[t]) + ": ctl itself no longer shows the failure there"
else: verdict = ""
core = "SUCCESS (P1 and G1 hold)" if allp1 and g1 else ("P1 holds on every comparison but G1 fails: not a success by the frozen rule" if allp1 else ("PARTIAL (P1 holds on some comparisons only)" if anyp1 else "FAILURE (P1 holds on neither text)"))
P(f"\nVERDICT by the frozen rules: {core}" + (f"; {verdict}" if verdict else "")); P(f"  P2 {'all pass' if all(res[k] for k in res if k[0] == 'P2') else 'not all pass'}; G2 {'all pass' if all(res[k] for k in res if k[0] == 'G2') else 'not all pass'}")
P("\nAgainst the existing method (PR #2664, read upright = base at 0°): rot at each tilt vs base at 0°")
for t in T: P(f"  PHerc{t}  base@0°: W {v(t, 'base', 0, 'W'):.1f} Bk {v(t, 'base', 0, 'B'):.1f} | rot " + " | ".join(f"{a}°: W {v(t, 'rot', a, 'W'):.1f} Bk {v(t, 'rot', a, 'B'):.1f}" for a in A))
if '0211' in T and all('r' in R[('0211', models[m], a, 'W')] for m in models for a in A):
    P("\nPHerc0211 written face: Pearson r with the winner's reference map, and AUC ink vs blank")
    for m in models: P(f"  {m:5s} " + " | ".join(f"{a}°: r {R[('0211', models[m], a, 'W')]['r']:+.3f} auc {R[('0211', models[m], a, 'W')]['auc']:.3f}" for a in A))
if md: open(md, 'w').write('\n'.join(out) + '\n')
if '--json' in sys.argv:
    import json
    J = {t: {m: {str(a): dict(W=R[(t, models[m], a, 'W')], B=R[(t, models[m], a, 'B')]) for a in A} for m in models} for t in T}
    json.dump(dict(step=step, models=models, floor=floor, tests={'|'.join(str(x) for x in k): bool(v_) for k, v_ in res.items()}, verdict=core, data=J), open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)

