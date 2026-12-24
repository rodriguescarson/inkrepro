"""reader_check.py <verdict_pinned.json> <verdict_main.json> <out.md> <out.json>

Rule 3 of the 21:28 IST addition to PREREG.md: the seed-42 start checkpoint as read by main's reader against the same
checkpoint as read by the pinned reader. W and Bk (share of pixels at 128 or more inside the known ink) at four angles on
two texts, 16 numbers. Reports every pair and the largest difference; above 2 points the two readers "differ".
The seed-43 start checkpoint is listed the same way, for information. It reads numbers only."""
import json, sys
A, B = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])); TX = [('0343', 'PHerc. 0343'), ('0211', 'PHerc. 0211')]; L = []; W = L.append; out = {}
for m, name in (('base', 'seed-42 start checkpoint'), ('b43', 'seed-43 start checkpoint')):
    rows = []
    for t, tn in TX:
        for a in (0, 15, 30, 45):
            for side in ('W', 'B'):
                x, y = 100 * A['data'][t][m][str(a)][side]['s128'], 100 * B['data'][t][m][str(a)][side]['s128']; rows.append(dict(text=t, angle=a, side=side, pinned=round(x, 2), main=round(y, 2), diff=round(y - x, 2)))
    mx = max(abs(r['diff']) for r in rows); out[m] = dict(rows=rows, max_abs_diff=mx, differ=bool(mx > 2))
    W(f"**{name}** ({len(rows)} numbers; largest difference {mx:.1f} points)"); W("")
    W("| Text | Angle | W, pinned reader | W, main's reader | Bk, pinned reader | Bk, main's reader |"); W("|---|---|---|---|---|---|")
    for t, tn in TX:
        for a in (0, 15, 30, 45):
            g = {r['side']: r for r in rows if r['text'] == t and r['angle'] == a}; W(f"| {tn} | {a}° | {g['W']['pinned']:.1f} | {g['W']['main']:.1f} | {g['B']['pinned']:.1f} | {g['B']['main']:.1f} |")
    W("")
out['rule'] = dict(model='base', limit=2.0, max_abs_diff=out['base']['max_abs_diff'], readers_differ=out['base']['differ'])
W(f"Rule 3 (seed-42 start checkpoint, limit 2 points): largest difference {out['base']['max_abs_diff']:.1f} points, so the two readers **{'differ' if out['base']['differ'] else 'agree'}**.")
open(sys.argv[3], 'w').write('\n'.join(L) + '\n'); json.dump(out, open(sys.argv[4], 'w'), indent=1); print('\n'.join(L))
