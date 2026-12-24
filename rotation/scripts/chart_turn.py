"""chart_turn.py <turn.csv> <out.png> [--models base,ctl,rot] [--note "..."]

The labelled test on scrolls outside the fine-tune: one column per hand-labelled surface, written face only.
Top row = AUC of the ink map against the hand labels (higher is better). Bottom row = share of hand-labelled BLANK
pixels the model calls ink at 128+ (lower is better). One y scale per row. Draws only what is in the csv.
Colours as in chart_tilt.py (violet/green pass the dataviz validator; grey = context)."""
import csv, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
src, out = sys.argv[1], sys.argv[2]
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
models = arg('--models', 'base,ctl,rot').split(',')
note = arg('--note', "Image stack turned in its own plane, read, and the ink map turned back before scoring against the hand labels. Fine-tune seed 42, step 3,000.")
R = list(csv.DictReader(open(src)))
side = {}                                                                   # written face = the side where the stock model at level agrees with the labels
for r in R:
    if r['model'] == 'base' and int(r['angle']) == 0: side.setdefault(r['surface'], []).append((float(r['auc_ink_vs_blank']), r['side']))
side = {s: max(v)[1] for s, v in side.items()}
D = {(r['surface'], r['model'], int(r['angle'])): r for r in R if r['side'] == side[r['surface']]}
surf = []
for r in R:
    if r['surface'] not in surf: surf.append(r['surface'])
scroll = {r['surface']: r['scroll'] for r in R}
INK, SUB, GRID = "#191919", "#666666", "#e6e6e6"
LOOK = {"base": ("stock ink_9um", "#5c5c5c"), "ctl": ("fine-tuned, stock augmentation", "#6a4ce2"), "rot": ("fine-tuned, any-angle rotation", "#008a17"),
        "ctlb": ("fine-tuned, stock augmentation", "#6a4ce2"), "rotb": ("fine-tuned, any-angle rotation", "#008a17"),
        "ctlc": ("fine-tuned, stock augmentation", "#6a4ce2"), "rotc": ("fine-tuned, any-angle rotation", "#008a17")}
A = sorted({int(r['angle']) for r in R if int(r['angle']) <= 45})
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
n = len(surf); fig, axs = plt.subplots(2, n, figsize=(3.05 * n + 0.6, 6.6), dpi=170, sharey='row')
rows = (("auc_ink_vs_blank", "AUC against hand labels", (0.45, 0.85), [0.5, 0.6, 0.7, 0.8], lambda v: f"{v:.2f}", 1.0, 0.021),
        ("share_ge128_on_blank", "hand-labelled blank called ink", (0, 62), [0, 20, 40, 60], lambda v: f"{v:.0f}%", 100.0, 3.6))
for i, (col, yl, ylim, yt, fmt, mul, gap) in enumerate(rows):
    for j, s in enumerate(surf):
        ax = axs[i][j]; ends = []
        for m in models:
            if (s, m, A[0]) not in D: continue
            name, c = LOOK[m]; y = [mul * float(D[(s, m, a)][col]) for a in A]
            ax.plot(A, y, color=c, lw=2, solid_capstyle="round", solid_joinstyle="round", zorder=3)
            ax.plot(A, y, ls="none", marker="o", ms=7, mfc=c, mec="white", mew=1.5, zorder=4); ends.append((y[-1], fmt(y[-1]), c))
        ends.sort(); last = -1e9
        for yv, lab, c in ends:                                         # end labels in text ink, nudged apart
            yy = max(yv, last + gap); last = yy
            ax.annotate(lab, (A[-1], yv), xytext=(A[-1] + 5.2, yy), fontsize=8, color=INK, va="center", ha="left", annotation_clip=False)
            ax.plot([A[-1] + 3.2], [yy], marker="s", ms=4.2, color=c, clip_on=False, zorder=5)
        ax.set_xlim(-4, A[-1] + 4); ax.set_ylim(*ylim); ax.set_xticks(A); ax.set_xticklabels([f"{a}°" for a in A]); ax.set_yticks(yt)
        ax.set_yticklabels([fmt(v) if i == 0 else (f"{v}%" if v else "0") for v in yt])
        if i == 0: ax.axhline(0.5, color="#bdbdbd", lw=0.9, ls=(0, (3, 3)), zorder=1)
        ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0, colors=SUB)
        for s_ in ("top", "right", "left"): ax.spines[s_].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        if i == 0: ax.set_title(f"{scroll[s].replace('PHerc', 'PHerc. ')}\n{s}", fontsize=9, color=INK, loc="left", pad=8)
        if i == 1: ax.set_xlabel("degrees turned", color=SUB)
        if j == 0: ax.set_ylabel(yl, color=SUB)
h = [plt.Line2D([0], [0], color=LOOK[m][1], lw=2, marker="o", ms=7, mfc=LOOK[m][1], mec="white", mew=1.4, label=LOOK[m][0]) for m in models]
fig.legend(handles=h, loc="upper left", bbox_to_anchor=(0.045, 0.94), ncol=len(models), frameon=False, fontsize=9, handlelength=2.2, columnspacing=2.2, labelcolor=INK)
fig.suptitle("Hand-labelled surfaces on three scrolls the fine-tune never saw, as each is turned", x=0.05, y=0.985, ha="left", fontsize=11.5, color=INK, fontweight="bold")
fig.text(0.05, 0.012, note + " Dashed line = chance.", fontsize=7.8, color=SUB)
fig.tight_layout(rect=(0.02, 0.03, 0.975, 0.9)); fig.subplots_adjust(wspace=0.34, hspace=0.3); fig.savefig(out, facecolor="white"); print("wrote", out)
