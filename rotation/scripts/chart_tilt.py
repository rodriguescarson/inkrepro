"""chart_tilt.py <verdict.json> <out.png> [--title "..."]

Small multiples of the tilt test: one row per known text, left = share of the known ink called ink on the BLANK face
(false ink), right = the same on the WRITTEN face. One y scale for all four panels. Reads the numbers judge.py wrote;
draws nothing that is not in that file. Colours checked with the dataviz validator (violet/green pass; grey = context)."""
import json, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
J = json.load(open(sys.argv[1])); out = sys.argv[2]
title = sys.argv[sys.argv.index('--title') + 1] if '--title' in sys.argv else "Ink called by each model as the same surface is rendered further off level"
INK, SUB, GRID = "#191919", "#666666", "#e6e6e6"
S = [("base", "stock ink_9um", "#5c5c5c", 2.0, "o"), ("b43", "stock, other seed", "#b0b0b0", 1.2, None), ("ctl", "fine-tuned, stock augmentation", "#6a4ce2", 2.0, "o"), ("rot", "fine-tuned, any-angle rotation", "#008a17", 2.0, "o")]
A = [0, 15, 30, 45]; texts = [("0343", "PHerc. 0343 (18 known letters)"), ("0211", "PHerc. 0211 (three known lines)")]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
fig, axs = plt.subplots(2, 2, figsize=(11, 7.2), dpi=170, sharey=True)
for r, (t, tname) in enumerate(texts):
    for c, (side, sname) in enumerate((("B", "blank face: false ink"), ("W", "written face"))):
        ax = axs[r][c]; ends = []
        for key, name, col, lw, mk in S:
            if key not in J["data"][t]: continue
            y = [100 * J["data"][t][key][str(a)][side]["s128"] for a in A]
            ax.plot(A, y, color=col, lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=3 if mk else 2)
            if mk: ax.plot(A, y, ls="none", marker="o", ms=7.5, mfc=col, mec="white", mew=1.6, zorder=4)
            if mk: ends.append((y[-1], f"{y[-1]:.0f}%", col))
        ends.sort(); last = -99
        for yv, lab, col in ends:                                   # end labels in text ink, nudged apart so they never collide
            yy = max(yv, last + 4.2); last = yy
            ax.annotate(lab, (45, yv), xytext=(49.2, yy), fontsize=8.5, color=INK, va="center", ha="left", annotation_clip=False)
            ax.plot([47.6], [yy], marker="s", ms=4.5, color=col, clip_on=False, zorder=5)
        ax.set_xlim(-3, 48); ax.set_ylim(0, 70); ax.set_xticks(A); ax.set_xticklabels([f"{a}°" for a in A]); ax.set_yticks([0, 20, 40, 60]); ax.set_yticklabels(["0", "20%", "40%", "60%"])
        ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0, colors=SUB)
        for s_ in ("top", "right", "left"): ax.spines[s_].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.set_title(f"{tname}, {sname}", fontsize=9.5, color=INK, loc="left", pad=8)
        if r == 1: ax.set_xlabel("degrees off level", color=SUB)
        if c == 0: ax.set_ylabel("share of known-ink pixels at 128+ of 255", color=SUB)
h = [plt.Line2D([0], [0], color=col, lw=lw, marker=mk, ms=7 if mk else 0, mfc=col, mec="white", mew=1.4, label=name) for _, name, col, lw, mk in S]
fig.legend(handles=h, loc="upper left", bbox_to_anchor=(0.055, 0.945), ncol=4, frameon=False, fontsize=9, handlelength=2.2, columnspacing=2.2, labelcolor=INK)
fig.suptitle(title, x=0.06, y=0.985, ha="left", fontsize=11.5, color=INK, fontweight="bold")
fig.text(0.06, 0.012, f"Step {int(J['step'])} of the fine-tune. Same mesh rendered at four angles; no image was rotated before reading. Lower is better on the blank face.", fontsize=8, color=SUB)
fig.tight_layout(rect=(0.03, 0.03, 0.97, 0.915)); fig.subplots_adjust(wspace=0.2, hspace=0.36); fig.savefig(out, facecolor="white"); print("wrote", out)
