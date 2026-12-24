"""pairs_table.py <out.md> <out.json> seed:step=verdict.json [seed:step=verdict.json ...]

One table over every checkpoint pair that judge.py has read (a pair = control and rotation arm of one seed at one step).
For each pair and each of the four tilted comparisons (two texts x 30, 45 degrees): control Bk, rotation Bk, the gap in points,
the ratio, and whether "half or less" (P1) is met. Then the counts the frozen rules ask for. It reads numbers only."""
import json, sys
out_md, out_json = sys.argv[1], sys.argv[2]; P = []
for a in sys.argv[3:]:
    k, path = a.split('='); seed, step = k.split(':'); P.append((int(seed), int(step), json.load(open(path))))
TX = [('0343', 'PHerc. 0343'), ('0211', 'PHerc. 0211')]; CMP = [(t, a) for t, _ in TX for a in (30, 45)]
bk = lambda V, t, m, a: 100 * V['data'][t][m][str(a)]['B']['s128']; w = lambda V, t, m, a: 100 * V['data'][t][m][str(a)]['W']['s128']
rows = []; L = []; W = L.append
W("| Seed | Step | " + " | ".join(f"{dict(TX)[t]} {a}°" for t, a in CMP) + " | Half or less | Lower |"); W("|---|---|" + "---|" * len(CMP) + "---|---|")
for seed, step, V in sorted(P, key=lambda x: (x[0], x[1])):
    cells = []; half = low = 0; rec = dict(seed=seed, step=step, cmp={})
    for t, a in CMP:
        c, r = bk(V, t, 'ctl', a), bk(V, t, 'rot', a); h = r <= c / 2; half += h; low += r < c
        cells.append(f"{r:.1f} vs {c:.1f} ({c - r:+.1f})" + ("" if h else " ✗")); rec['cmp'][f"{t}|{a}"] = dict(ctl=round(c, 2), rot=round(r, 2), gap=round(c - r, 2), ratio=round(r / c, 3), half=bool(h))
    g1 = all(w(V, t, 'rot', 0) >= 0.8 * w(V, t, 'ctl', 0) and bk(V, t, 'rot', 0) <= bk(V, t, 'ctl', 0) + 2 for t, _ in TX)
    rec.update(half=int(half), lower=int(low), g1=bool(g1), ge10=int(sum(c['gap'] >= 10 for c in rec['cmp'].values())), g1_text={t: bool(w(V, t, 'rot', 0) >= 0.8 * w(V, t, 'ctl', 0) and bk(V, t, 'rot', 0) <= bk(V, t, 'ctl', 0) + 2) for t, _ in TX},
               level={t: dict(ctl_W=round(w(V, t, 'ctl', 0), 1), rot_W=round(w(V, t, 'rot', 0), 1), ctl_B=round(bk(V, t, 'ctl', 0), 1), rot_B=round(bk(V, t, 'rot', 0), 1),
                              ctl_auc=V['data'][t]['ctl']['0']['W'].get('auc'), rot_auc=V['data'][t]['rot']['0']['W'].get('auc')) for t, _ in TX})
    rows.append(rec); W(f"| {seed} | {step:,} | " + " | ".join(cells) + f" | {half} of 4 | {low} of 4 |")
allc = [c for r in rows for c in r['cmp'].values()]; n = len(allc)
S = dict(pairs=len(rows), comparisons=n, lower=sum(c['rot'] < c['ctl'] for c in allc), half=sum(c['half'] for c in allc), gap_min=min(c['gap'] for c in allc), gap_max=max(c['gap'] for c in allc),
         ratio_min=min(c['ratio'] for c in allc), ratio_max=max(c['ratio'] for c in allc), g1_pairs=sum(r['g1'] for r in rows))
last = [r for r in rows if r['step'] == max(x['step'] for x in rows)]; lc = [c for r in last for c in r['cmp'].values()]
S['final'] = dict(seeds=[r['seed'] for r in last], comparisons=len(lc), lower=sum(c['rot'] < c['ctl'] for c in lc), half=sum(c['half'] for c in lc), gap_min=min(c['gap'] for c in lc), gap_max=max(c['gap'] for c in lc),
                  ratio_min=min(c['ratio'] for c in lc), ratio_max=max(c['ratio'] for c in lc), g1=sum(r['g1'] for r in last),
                  spread_ctl=max(max(r['cmp'][k]['ctl'] for r in last) - min(r['cmp'][k]['ctl'] for r in last) for k in last[0]['cmp']),
                  spread_rot=max(max(r['cmp'][k]['rot'] for r in last) - min(r['cmp'][k]['rot'] for r in last) for k in last[0]['cmp']))
W(""); W(f"Each cell: rotation arm's Bk against its control's, with the gap in points; ✗ marks a comparison that misses \"half or less\".")
W(f"Over {S['pairs']} pairs and {n} comparisons: the rotation arm is lower in {S['lower']}, by {S['gap_min']:.1f} to {S['gap_max']:.1f} points; \"half or less\" is met in {S['half']}; the level check (G1) holds for {S['g1_pairs']} of {S['pairs']} pairs.")
open(out_md, 'w').write('\n'.join(L) + '\n'); json.dump(dict(rows=rows, summary=S), open(out_json, 'w'), indent=1); print('\n'.join(L)); print(json.dumps(S))
