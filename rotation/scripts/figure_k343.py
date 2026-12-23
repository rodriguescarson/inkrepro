"""figure_k343.py <maps_dir> <out.png> <tag:label> [<tag:label> ...]

Before/after picture for the PHerc0343 known letters (regrown patch k343_L5): the same seven letters, letter side
(reverse layer order), at 0 / 15 / 30 / 45 degrees off level (rows), one column per model tag. Maps are named
<piece>__<tag>__d+0_reverse.tif with piece = k343_L5_lvx / _m15 / _m30 / _m45 (direct renders of the turned mesh; no
image was rotated before reading). For display each map is brought back to the level frame with an affine fitted in 3D
(nodes of the turned mesh matched to the nearest node of the original patch), then turned 180 degrees (the text is upside
down in the +z-down frame). One grey scale for every tile, no per-tile stretch. Same method as run/angle_sweep_figure.py.
A picture for a person to look at; it measures nothing."""
import json, os, sys
import cv2, numpy as np
from scipy.spatial import cKDTree
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "run")); sys.path.insert(0, os.path.join(ROOT, "run", "panel")); sys.path.insert(0, os.path.join(ROOT, "run", "job"))
from regrow_check import load  # noqa: E402
from make_tiles_regrow import patch_info, window, read  # noqa: E402
MAPS, out = sys.argv[1], sys.argv[2]; cols = [a.split(":", 1) for a in sys.argv[3:]]
info0 = patch_info("k343_L5")
kl = json.load(open(f"{ROOT}/results/regrow2/k343_L5_letters_raw.json"))["letters"]
y, x, h, w, _, _ = window(info0, np.mean([L["raw_xy"] for L in kl if L["id"] <= 7], 0)); y += h // 4; h = h // 2
M0 = np.vstack([np.array(info0["M"]), [0, 0, 1]])
X0, Y0, Z0, V0 = load(f"{ROOT}/results/regrow2/patches/k343_L5")
s0 = float(json.load(open(f"{ROOT}/results/regrow2/patches/k343_L5/meta.json"))["scale"][0])
rc0 = np.argwhere(V0); tree = cKDTree(np.stack([X0[V0], Y0[V0], Z0[V0]], 1))
rows = []
for d, piece in ((0, "k343_L5_lvx"), (15, "k343_L5_m15"), (30, "k343_L5_m30"), (45, "k343_L5_m45")):
    X, Y, Z, V = load(f"{ROOT}/results/regrow2/patches_lvx/{piece}")
    rc = np.argwhere(V)[::7]; dist, k = tree.query(np.stack([X[V], Y[V], Z[V]], 1)[::7]); ok = dist < 6
    A = np.concatenate([rc[ok][:, ::-1] / s0, np.ones((ok.sum(), 1))], 1); Bt = rc0[k[ok]][:, ::-1] / s0; keep = np.ones(len(A), bool)
    for _ in range(4):
        T, *_ = np.linalg.lstsq(A[keep], Bt[keep], rcond=None); keep = np.abs(A @ T - Bt).max(1) < 1.5 / s0
    Mt = np.vstack([T.T, [0, 0, 1]]); tiles = []
    for tag, label in cols:
        f = f"{MAPS}/{piece}__{tag}__d+0_reverse.tif"
        if not os.path.exists(f): c = np.full((h // 2, w // 2), 128, np.uint8); cv2.putText(c, "missing", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.2, 255, 3)
        else:
            lv = cv2.warpAffine(np.ascontiguousarray(read(f)), (M0 @ Mt)[:2], (info0["shape"][1], info0["shape"][0]), flags=cv2.INTER_LINEAR, borderValue=0)
            c = cv2.resize(np.ascontiguousarray(lv[y:y + h, x:x + w][::-1, ::-1]), (w // 2, h // 2), interpolation=cv2.INTER_AREA)
        tiles.append(cv2.copyMakeBorder(c, 0, 6, 0, 6, cv2.BORDER_CONSTANT, value=255))
    r = np.hstack(tiles); r = cv2.copyMakeBorder(r, 0, 0, 150, 0, cv2.BORDER_CONSTANT, value=255)
    cv2.putText(r, f"{d} deg", (8, r.shape[0] // 2), cv2.FONT_HERSHEY_SIMPLEX, 1.1, 0, 3, cv2.LINE_AA); rows.append(r)
    print(piece, "affine fit kept", int(keep.sum()), "nodes")
G = np.vstack(rows); head = np.full((70, G.shape[1]), 255, np.uint8); tw = (G.shape[1] - 150) // len(cols)
for i, (tag, label) in enumerate(cols): cv2.putText(head, label, (150 + i * tw + 10, 48), cv2.FONT_HERSHEY_SIMPLEX, 1.0, 0, 2, cv2.LINE_AA)
cv2.imwrite(out, np.vstack([head, G])); print("wrote", out, np.vstack([head, G]).shape)
