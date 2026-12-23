"""figure_turn.py <crops_dir> <out.png> [--angle 45] [--models base,ctl,rot] [--surfaces a,b,...]

Side-by-side pictures from the labelled test: one row per hand-labelled surface, the same window in every column.
Columns: CT, hand label, stock model at level, then each model at the chosen angle (ink map already turned back
onto the level frame by the kernel). Written face only. The crops are pasted as the kernel wrote them: no contrast
change, no selection beyond the one window per surface the kernel picked before any model was read."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
ang = int(arg('--angle', '45')); models = arg('--models', 'base,ctl,rot').split(',')
NAME = {"base": "stock ink_9um", "ctl": "fine-tuned, stock augmentation", "rot": "fine-tuned, any-angle rotation",
        "ctlb": "fine-tuned, stock augmentation (seed 43)", "rotb": "fine-tuned, any-angle rotation (seed 43)"}
surf = sorted({f.split('__')[0] for f in os.listdir(src) if f.endswith('__window.json')})
if '--surfaces' in sys.argv: surf = [s for s in arg('--surfaces', '').split(',') if s in surf]
W, H, PAD, HEAD, LEFT = 512, 341, 10, 64, 196
cols = [("CT, middle layer", lambda s, side: f"{s}__ct.png"), ("hand label", lambda s, side: f"{s}__label.png"),
        (f"{NAME['base']}, level", lambda s, side: f"{s}__base__a00__{side}.png")]
cols += [(f"{NAME[m]}, turned {ang}°", (lambda m: lambda s, side: f"{s}__{m}__a{ang:02d}__{side}.png")(m)) for m in models]
def font(sz):
    for p in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()
F, FS = font(19), font(16)
cv = Image.new("RGB", (LEFT + len(cols) * (W + PAD) + PAD, HEAD + len(surf) * (H + PAD) + PAD), "white"); d = ImageDraw.Draw(cv)
for j, (t, _) in enumerate(cols):
    x = LEFT + PAD + j * (W + PAD); words = t.split(', ')
    d.text((x, 10), words[0], fill="#191919", font=F)
    if len(words) > 1: d.text((x, 36), ', '.join(words[1:]), fill="#666666", font=FS)
miss = []
for i, s in enumerate(surf):
    wj = json.load(open(os.path.join(src, f"{s}__window.json"))); side = wj["written_side"]; y = HEAD + i * (H + PAD)
    d.text((8, y + 6), s, fill="#191919", font=F); d.text((8, y + 32), "window y,x,h,w", fill="#666666", font=FS); d.text((8, y + 52), ','.join(str(v) for v in wj["window_yxhw"]), fill="#666666", font=FS)
    for j, (_, fn) in enumerate(cols):
        p = os.path.join(src, fn(s, side))
        if not os.path.exists(p): miss.append(os.path.basename(p)); continue
        cv.paste(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS), (LEFT + PAD + j * (W + PAD), y))
cv.save(out); print("wrote", out, cv.size, "surfaces", surf, "missing", miss)
