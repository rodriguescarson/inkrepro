"""reader_maps.py <maps_dir_pinned> <maps_dir_main> <out.json>

The stock checkpoints' ink maps as written by the pinned reader and by main's reader, compared pixel by pixel: how many of the
maps are identical, the largest grey-level difference, the share of pixels that differ, and the share that change side at 128.
Needs numpy, tifffile and imagecodecs. It reads the maps only."""
import sys, os, json, numpy as np, tifffile
A, B, out = sys.argv[1], sys.argv[2], sys.argv[3]; rows = []
for m in ('base', 'b43'):
    for r in ('a211_t00', 'a211_t15', 'a211_t30', 'a211_t45', 'k343_L5_lvx', 'k343_L5_m15', 'k343_L5_m30', 'k343_L5_m45'):
        for suf in ('', '_reverse'):
            f = f"{r}__{m}__d+0{suf}.tif"; pa, pb = os.path.join(A, f), os.path.join(B, f)
            if not (os.path.exists(pa) and os.path.exists(pb)): rows.append(dict(file=f, missing=True)); continue
            a, b = tifffile.imread(pa), tifffile.imread(pb)
            if a.shape != b.shape: rows.append(dict(file=f, shape_a=list(a.shape), shape_b=list(b.shape))); continue
            d = np.abs(a.astype(np.int32) - b.astype(np.int32))
            rows.append(dict(file=f, model=m, shape=list(a.shape), dtype=str(a.dtype), identical=bool((d == 0).all()), max_abs=int(d.max()), share_differ=float((d > 0).mean()), share_gt2=float((d > 2).mean()),
                             flips_at_128=float(((a >= 128) != (b >= 128)).mean())))
ok = [r for r in rows if 'identical' in r]
S = {m: dict(maps=sum(r['model'] == m for r in ok), identical=sum(r['identical'] for r in ok if r['model'] == m), max_abs=max(r['max_abs'] for r in ok if r['model'] == m),
             share_differ_max=max(r['share_differ'] for r in ok if r['model'] == m), flips_at_128_max=max(r['flips_at_128'] for r in ok if r['model'] == m)) for m in ('base', 'b43') if any(r['model'] == m for r in ok)}
json.dump(dict(summary=S, rows=rows), open(out, 'w'), indent=1); print(json.dumps(S)); print([r for r in rows if 'identical' not in r][:4])
