"""table.py <label>=<score.json> [...]   one row per read: agreement with the ordinary mesh-based read of the same pixels, and ink called in each layer order.
The written face of this PHerc. 0343 patch is the 'reverse' layer order; 'forward' shows the blank back of the sheet."""
import json, sys
rows = []
for a in sys.argv[1:]:
    lab, p = a.split('=', 1); d = {x['direction']: x for x in json.load(open(p))['blocks']}
    w, b = d['reverse'], d['forward']
    rows.append((lab, w['r_with_standard_reverse'], w['iou128_with_standard_reverse'], 100 * w['share128'], 100 * b['share128'], w['pixels']))
print("| Read | r with the ordinary read | overlap at 128+ (IoU) | written order, % at 128+ | blank order, % at 128+ | pixels |"); print("|---|---|---|---|---|---|")
for r in rows: print(f"| {r[0]} | {r[1]:+.2f} | {r[2]:.2f} | {r[3]:.1f} | {r[4]:.1f} | {r[5]} |")
