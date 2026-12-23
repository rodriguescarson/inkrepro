"""build_release.py [--out release/rotation]

Builds the release folder for the rotation experiment: README.md with every number read from the result files
(nothing typed by hand), plus copies of the figures, the score files, the frozen rules with their checksums, the patch
and the scripts. Sections for runs that do not exist yet are left out, and the README says which are missing.
It publishes nothing: it only writes the folder."""
import csv, hashlib, json, os, shutil, sys
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.abspath(os.path.join(here, '..', '..'))
OUT = os.path.join(root, sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'release/rotation'); RES = os.path.join(root, 'results', 'rot')
ld = lambda *p: json.load(open(os.path.join(RES, *p))) if os.path.exists(os.path.join(RES, *p)) else None
V42, V43, VS1, VS2, VR4 = ld('verdict_main.json'), ld('verdict_seed43.json'), ld('verdict_step01000.json'), ld('verdict_step02000.json'), ld('verdict_rv4.json')
T42, T43 = ld('turn', 'turn_seed42.json'), ld('turn', 'turn_seed43.json')
K2 = os.path.join(root, 'run', 'kaggle', 'out', 'fl-rot-rep', 'out')
RT2 = json.load(open(os.path.join(K2, 'regtest_on.json'))) if os.path.exists(os.path.join(K2, 'regtest_on.json')) else None
assert V42, 'the first result is required'
A = [0, 15, 30, 45]; TX = [('0343', 'PHerc. 0343'), ('0211', 'PHerc. 0211')]
pc = lambda x: f"{100 * x:.0f}%"; p1 = lambda x: f"{100 * x:.1f}"
def val(V, t, m, a, side, k='s128'): return V['data'][t][m][str(a)][side][k]
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()
L = []; W = L.append
def table(head, rows):
    W('| ' + ' | '.join(head) + ' |'); W('|' + '---|' * len(head))
    for r in rows: W('| ' + ' | '.join(str(x) for x in r) + ' |')
    W('')
def tests(V):
    t = V['tests']; p1n = sum(t[f'P1|{x}|{a}'] for x, _ in TX for a in (30, 45)); g1 = all(t[f'G1|{x}'] for x, _ in TX)
    return p1n, g1, sum(t[f'P2|{x}|{a}'] for x, _ in TX for a in (30, 45)), sum(t[f'G2|{x}|{a}'] for x, _ in TX for a in (30, 45))
P1N, G1, P2N, G2N = tests(V42)
bk = lambda V, t, m: [val(V, t, m, a, 'B') for a in A]

# ---------------------------------------------------------------- headline
W("# Any-angle turns in training, tested against the tilt failure of the 9 µm ink models"); W("")
W("On a patch whose text rows sit 15 to 45 degrees off the image axes, the 9 µm ink models call ink where there is none")
W("([levelling](../levelling/README.md), November 2026). Uri Kartoun named the likely cause in")
W("[villa PR #2664](https://github.com/ScrollPrize/villa/pull/2664): training turns patches by quarter turns only. His remedy")
W("works on the reading side: turn the render upright, read it, turn the result back.")
W(""); W("This folder tests the other remedy, on the training side. Two fine-tunes of the public `ink_9um` model that differ in one")
W("thing: one of them also turns each training patch by a random angle. Everything else is the same, including the seed.")
W(""); W("Measured on 22 and 23 December 2026. The pass and fail rules were written down, with a checksum, before training.")
W(""); W("## The short answer"); W("")
VV = [V42] + ([V43] if V43 else [])   # every finished pair of fine-tunes at the final step
r30 = [val(V, t, 'rot', a, 'B') for V in VV for t, _ in TX for a in (30, 45)]; c30 = [val(V, t, 'ctl', a, 'B') for V in VV for t, _ in TX for a in (30, 45)]
gall = [100 * (c - r) for c, r in zip(c30, r30)]; ratio = [r / c for c, r in zip(c30, r30)]; half = sum(r <= 0.5 * c for c, r in zip(c30, r30))
W(f"- **It lowers the false ink under tilt in every comparison{', with both seeds' if V43 else ''}.** On two texts with a known answer, tilted 30 and 45 degrees, the rotation-trained model calls ink on {pc(min(r30))} to {pc(max(r30))} of the")
W(f"  letter area on the blank side of the sheet, where there is nothing to find. The control fine-tune calls {pc(min(c30))} to {pc(max(c30))}.")
W(f"  That is {min(gall):.0f} to {max(gall):.0f} points lower in all {len(gall)} comparisons; the rotation arm's false ink is {100 * min(ratio):.0f}% to {100 * max(ratio):.0f}% of its control's.")
verd = {4: "a pass", 0: "a fail"}.get(P1N, "a partial pass")
W(f"- **By my own rules the first run is {verd}.** The bar was \"half the control's false ink or less\". {P1N} of 4 comparisons clear it" + ("." if P1N == 4 else
  f"; the miss is PHerc. 0211 at 45 degrees, {p1(val(V42, '0211', 'rot', 45, 'B'))} per cent against a bar of {p1(0.5 * val(V42, '0211', 'ctl', 45, 'B'))}."))
if V43:
    n43, g43, _, _ = tests(V43); rep = n43 >= 3 and g43
    W(f"- **A second seed {'repeats the pass' if rep else 'does not repeat the pass'}.** With fine-tune seed 43, {n43} of 4 comparisons clear the bar" + (" and nothing is lost at level." if g43 else ", and the level check fails.") +
      ("" if rep else f" The rule for \"it repeats\" was 3 of 4, so by that rule it does not. Over the two seeds, {half} of {len(gall)} comparisons reach \"half or less\": the fall is there every time, the size of it is not always what I asked for."))
W("- **It is not a full fix.** The rotation-trained model's false ink still rises with tilt"
  f" ({pc(val(V42, '0343', 'rot', 0, 'B'))} level to {pc(val(V42, '0343', 'rot', 45, 'B'))} at 45 degrees on PHerc. 0343, {pc(val(V42, '0211', 'rot', 0, 'B'))} to {pc(val(V42, '0211', 'rot', 45, 'B'))} on PHerc. 0211).")
W("  Reading upright with the stock model is still cleaner on the blank face.")
if T42:
    c = T42['counts']
    W(f"- **On hand labels from three other scrolls, it beats the control under tilt on {c['AUC|control']['tilted']} of 10 comparisons, and the stock model on {c['AUC|stock']['tilted']} of 10.**")
    W(f"  A 3,000-step fine-tune on one scroll costs accuracy on other scrolls, and at level the stock model is ahead on {5 - c['AUC|stock']['level']} of 5 surfaces.")
if VR4: W(f"- **Reader V4 is already cleaner than either fine-tune.** On PHerc. 0211, which is not in its training list, it calls {pc(val(VR4, '0211', 'rv4', 0, 'B'))} of the letter area on the blank side level and {pc(val(VR4, '0211', 'rv4', 45, 'B'))} at 45 degrees. Its false ink still grows with tilt, from a lower start.")
W("- **So this is a recommendation, not a new reader.** Put any-angle turns in the augmentation of the next full training run.")
W("  The checkpoints here are evidence for that. They are not meant to replace `ink_9um`."); W("")

# ---------------------------------------------------------------- the change
W("## The change"); W("")
W("One transform ahead of the existing mirrors and quarter turns: with probability 0.7, turn the 3D patch in its own plane by")
W("a uniform angle between -45 and +45 degrees. The quarter turns that follow make that every angle. The label and the")
W("supervision mask turn with the image. What falls outside the source patch is zero in the image and unsupervised in the mask.")
W(""); W("It is 17 added lines in `vesuvius/src/vesuvius/ink_detection/data/augmentations.py`, switched on by an environment variable")
W("so that the control arm runs the same file: [`augmentation.patch`](augmentation.patch), against villa commit `0fb38c4`.")
W(""); W("Before training, a test checked that the label stays on the image after the transform (overlap 0.997 or more on 60 draws" + (f"; {RT2['iou_min']} or more when the same test ran again before the second-seed run" if RT2 else "") + "),")
W("and that with the switch off no patch is turned: [`results/regtest_on.json`](results/regtest_on.json), [`results/regtest_off.json`](results/regtest_off.json).")
W(""); W("Villa's main branch has since moved ink training onto `vc_reader.transforms`, which already has an `Affine` transform with a")
W("`degrees` argument. I have not ported or tested the option there."); W("")

# ---------------------------------------------------------------- the test
W("## The test"); W("")
table(["", "Control", "Rotation"], [
    ["Start", "`scrollprize/ink_9um`, `hybrid_3d2d-seed42/step-075000.pth`", "the same"],
    ["Augmentation", "stock", "stock, plus the any-angle turn (p = 0.7)"],
    ["Training data", "the five public 9.362 µm labelled segments of PHerc. 0139 (w035, w039, w040, w041, w044), 5,786 patches", "the same"],
    ["Schedule", "3,000 steps, batch 64, SGD, learning rate 0.002 (a fifth of the original), seed 42", "the same"],
    ["Code", "villa commit `0fb38c45`", "the same, with the switch on"]])
W("Both arms ran side by side on one free Kaggle session (two T4 cards, 224 minutes).")
W(""); W("The test renders are the tilt series from the levelling write-up. The mesh itself is turned 0, 15, 30 and 45 degrees and")
W("rendered with `vc_render_tifxyz`; no image is rotated. Two texts with a known answer:")
W(""); W("- **PHerc. 0343**, my own grown patch over Erwin Nieuwlaar's 18 published letter boxes.")
W("- **PHerc. 0211**, three lines from the winning submission's reference map.")
W(""); W("Each render is read in both layer orders. One order shows the written face. The other shows the back of the same sheet, where")
W("there is nothing to find, so anything a model calls ink inside the letter shapes there is false.")
W(""); W("The rules, frozen before any ink map existed, are in [`prereg/PREREG.md`](prereg/PREREG.md). Later additions are dated sections")
W("at the bottom of that file; each has its own checksum and time in [`prereg/PREREG.md.sha256`](prereg/PREREG.md.sha256)."); W("")

# ---------------------------------------------------------------- result
W("## What happened"); W("")
W("Share of the known-ink pixels each model calls ink (128 or more out of 255), fine-tune seed 42, step 3,000."); W("")
NM = [('base', 'stock `ink_9um` seed 42'), ('b43', 'stock `ink_9um` seed 43'), ('ctl', 'control fine-tune'), ('rot', 'rotation fine-tune')]
for t, tn in TX:
    W(f"**{tn}**"); W("")
    table(["Degrees off level"] + [str(a) for a in A], [[f"{n}, {s}"] + [pc(val(V42, t, m, a, k)) for a in A] for m, n in NM for k, s in (('W', 'written side'), ('B', 'blank side'))])
W("![false ink and written-face ink at four angles](figures/tilt_main.png)"); W("")
W(f"Two stock models that differ only in seed are {V42['floor']['0343']['B']:.0f} to {V42['floor']['0211']['B']:.0f} points apart on the blank side at worst. The gap between the control")
gaps = [100 * (val(V42, t, 'ctl', a, 'B') - val(V42, t, 'rot', a, 'B')) for t, _ in TX for a in (30, 45)]
W(f"and the rotation arm at 30 and 45 degrees is {min(gaps):.0f} to {max(gaps):.0f} points.")
W(""); W("The control still shows the failure, so the fine-tune data alone did not cure it. The difference is the turn."); W("")
W("### The rules, and how it scored"); W("")
rows = []
for t, tn in TX:
    for a in (30, 45):
        rows.append([f"P1 false ink when tilted, {tn}, {a}°", "rotation blank side ≤ half of control's", f"{p1(val(V42, t, 'rot', a, 'B'))} vs {p1(0.5 * val(V42, t, 'ctl', a, 'B'))}", "pass" if V42['tests'][f'P1|{t}|{a}'] else "**fail**"])
for t, tn in TX:
    for a in (30, 45):
        rows.append([f"P2 tilt no longer matters, {tn}, {a}°", "rotation blank side ≤ 2 × its level value + 2 points", f"{p1(val(V42, t, 'rot', a, 'B'))} vs {p1(2 * val(V42, t, 'rot', 0, 'B') + 0.02)}", "pass" if V42['tests'][f'P2|{t}|{a}'] else "**fail**"])
for t, tn in TX:
    rows.append([f"G1 no harm at level, {tn}", "written side ≥ 0.8 × control's; blank side ≤ control's + 2 points", f"written {p1(val(V42, t, 'rot', 0, 'W'))} vs {p1(0.8 * val(V42, t, 'ctl', 0, 'W'))}; blank {p1(val(V42, t, 'rot', 0, 'B'))} vs {p1(val(V42, t, 'ctl', 0, 'B') + 0.02)}", "pass" if V42['tests'][f'G1|{t}'] else "**fail**"])
for t, tn in TX:
    for a in (30, 45):
        d = lambda x: val(V42, t, 'rot', x, 'W') - val(V42, t, 'rot', x, 'B')
        rows.append([f"G2 the written side is still read, {tn}, {a}°", "written minus blank ≥ 0.8 × the same at level", f"{p1(d(a))} vs {p1(0.8 * d(0))}", "pass" if V42['tests'][f'G2|{t}|{a}'] else "**fail**"])
table(["Rule", "Bar", "Measured against the bar, per cent", "Result"], rows)
W(f"Success needed P1 on all four comparisons and G1. P1 holds on {P1N} of 4, G1 holds, P2 holds on {P2N} of 4, G2 on {G2N} of 4. **Verdict: {V42['verdict'].split(' (')[0].lower()}.**")
W(""); W("P2 is the rule that asks whether tilt has stopped mattering. It fails at 45 degrees on both texts. Tilt matters less, and it still matters."); W("")
W("![the same seven letters, three models, four angles](figures/k343_before_after.png)"); W("")
W("The same seven PHerc. 0343 letters at four angles, written side, each map carried back to the level frame. One grey scale, no")
W("per-panel stretch. Whether any of it reads as letters is for a person to judge, not for this table."); W("")
W("The usual summary numbers on PHerc. 0211, written side:"); W("")
table(["Degrees off level"] + [str(a) for a in A],
      [[f"{n}, correlation with the reference map"] + [f"{val(V42, '0211', m, a, 'W', 'r'):+.2f}" for a in A] for m, n in NM] +
      [[f"{n}, AUC ink against blank"] + [f"{val(V42, '0211', m, a, 'W', 'auc'):.2f}" for a in A] for m, n in NM])

# ---------------------------------------------------------------- second seed
if V43:
    n43, g43, p2_43, g2_43 = tests(V43)
    W("## A second seed"); W("")
    W("One run is one draw. Both arms were trained again with fine-tune seed 43, and the rule for \"it repeats\" was written before")
    W("that run existed: P1 on at least 3 of 4 comparisons, and G1 on both texts."); W("")
    W("The seed is more than a label. In the trainer at the pinned commit it sets the order the patches are drawn in (`ink_detection/config.py` line 450 and")
    W("`training/samplers.py` line 315) and the global random state (`training/train.py` line 381). Everything else is the same as the first run:")
    W("the same patch, the same data, the same settings ([`results/train_ctlb.json`](results/train_ctlb.json), [`results/train_rotb.json`](results/train_rotb.json))."); W("")
    for t, tn in TX:
        W(f"**{tn}**, blank side"); W("")
        table(["Degrees off level"] + [str(a) for a in A],
              [["control, seed 42"] + [pc(x) for x in bk(V42, t, 'ctl')], ["control, seed 43"] + [pc(x) for x in bk(V43, t, 'ctl')],
               ["rotation, seed 42"] + [pc(x) for x in bk(V42, t, 'rot')], ["rotation, seed 43"] + [pc(x) for x in bk(V43, t, 'rot')],
               ["control, mean of two"] + [pc((x + y) / 2) for x, y in zip(bk(V42, t, 'ctl'), bk(V43, t, 'ctl'))],
               ["rotation, mean of two"] + [pc((x + y) / 2) for x, y in zip(bk(V42, t, 'rot'), bk(V43, t, 'rot'))]])
    rows = [[f"P1, {tn}, {a}°", f"{p1(val(V43, t, 'rot', a, 'B'))} vs {p1(0.5 * val(V43, t, 'ctl', a, 'B'))}", "pass" if V43['tests'][f'P1|{t}|{a}'] else "**fail**"] for t, tn in TX for a in (30, 45)]
    rows += [[f"G1, {tn}", f"written {p1(val(V43, t, 'rot', 0, 'W'))} vs {p1(0.8 * val(V43, t, 'ctl', 0, 'W'))}; blank {p1(val(V43, t, 'rot', 0, 'B'))} vs {p1(val(V43, t, 'ctl', 0, 'B') + 0.02)}", "pass" if V43['tests'][f'G1|{t}'] else "**fail**"] for t, tn in TX]
    table(["Rule, seed 43", "Measured vs bar, per cent", "Result"], rows)
    sp = {m: max(abs(100 * (x - y)) for t, _ in TX for x, y in zip(bk(V42, t, m), bk(V43, t, m))) for m in ('ctl', 'rot')}; fl = max(V42['floor'][t]['B'] for t, _ in TX); big = max(sp['ctl'], sp['rot'], fl)
    g43s = [100 * (val(V43, t, 'ctl', a, 'B') - val(V43, t, 'rot', a, 'B')) for t, _ in TX for a in (30, 45)]
    W(f"**{'It repeats' if (n43 >= 3 and g43) else 'It does not repeat'}**: P1 on {n43} of 4, G1 {'holds' if g43 else 'fails'} (P2 on {p2_43} of 4, G2 on {g2_43} of 4).")
    W(""); W(f"Seed to seed, the same arm moves by up to {sp['ctl']:.0f} points (control) and {sp['rot']:.0f} points (rotation) on the blank side; the two stock seeds by up to {fl:.0f}.")
    W(f"The control-to-rotation gap at 30 and 45 degrees is {min(gaps):.0f} to {max(gaps):.0f} points with seed 42 and {min(g43s):.0f} to {max(g43s):.0f} with seed 43, " +
      (f"larger than the largest of those ({big:.0f}) in every comparison." if min(gaps + g43s) > big else f"against a largest seed-to-seed movement of {big:.0f}; where the gap is smaller than that, I do not claim it."))
    W(""); W(f"What repeats: the direction, in all {len(gall)} comparisons, and nothing lost at level. What does not: the bar of \"half or less\", met on {half} of {len(gall)}.")
    W(""); W("![second seed](figures/tilt_seed43.png)"); W("")
if VS1 and VS2:
    W("### Earlier in the fine-tune"); W("")
    W("The seed-42 checkpoints at 1,000 and 2,000 steps, on the same renders. Reported only; no rule was set for these."); W("")
    for t, tn in TX:
        table([f"{tn}, blank side", "30°", "45°"], [[f"{n}, step {s}"] + [pc(val(V, t, m, a, 'B')) for a in (30, 45)] for m, n in (('ctl', 'control'), ('rot', 'rotation')) for s, V in (('1,000', VS1), ('2,000', VS2), ('3,000', V42))])
    hs = {s: sum(val(V, t, 'rot', a, 'B') <= 0.5 * val(V, t, 'ctl', a, 'B') for t, _ in TX for a in (30, 45)) for s, V in (('1,000', VS1), ('2,000', VS2), ('3,000', V42))}
    wob = {m: max(100 * (max(val(V, t, m, a, 'B') for V in (VS1, VS2, V42)) - min(val(V, t, m, a, 'B') for V in (VS1, VS2, V42))) for t, _ in TX for a in (30, 45)) for m in ('ctl', 'rot')}
    gs = [100 * (val(V, t, 'ctl', a, 'B') - val(V, t, 'rot', a, 'B')) for V in (VS1, VS2, V42) + ((V43,) if V43 else ()) for t, _ in TX for a in (30, 45)]
    W(f"Held against the same \"half or less\" bar, the three checkpoints of the first run give {hs['1,000']}, {hs['2,000']} and {hs['3,000']} of 4. So where a run lands against that bar depends on when it is stopped:")
    W(f"from one checkpoint to the next the rotation arm moves by up to {wob['rot']:.0f} points and the control by up to {wob['ctl']:.0f}. The gap between the arms is larger than that at every checkpoint")
    W(f"({min(gs):.0f} to {max(gs):.0f} points over all {len(gs)} comparisons made here)."); W("")

# ---------------------------------------------------------------- existing methods
W("## Against what already exists"); W("")
W("**Reading upright** is the existing remedy (PR #2664). On this series that is the stock model on the level render. The rotation")
W("fine-tune, read at whatever angle the patch came out, against it:"); W("")
for t, tn in TX:
    table([tn, "written side", "blank side"], [["stock, read upright (0°)", pc(val(V42, t, 'base', 0, 'W')), pc(val(V42, t, 'base', 0, 'B'))]] +
          [[f"rotation fine-tune at {a}°", pc(val(V42, t, 'rot', a, 'W')), pc(val(V42, t, 'rot', a, 'B'))] for a in A])
W("Reading upright keeps the blank side cleaner. It also needs the patch's angle to be known first. The two remedies do not")
W("compete: a model trained with turns can still be read upright."); W("")
if VR4:
    r4 = lambda t, a, side, k='s128': val(VR4, t, 'rv4', a, side, k)
    W("**Reader V4** ([`domenicor046/reader-v4`](https://huggingface.co/domenicor046/reader-v4)) is a recent public ink model. It was trained with a different loss on thin")
    W("centreline labels, so it draws pen-width strokes and covers less of each letter's area on both sides of the sheet. Its published weights, read on the same eight renders:"); W("")
    for t, tn in TX:
        table([tn] + [f"{a}°" for a in A], [["Reader V4, written side"] + [pc(r4(t, a, 'W')) for a in A], ["Reader V4, blank side"] + [pc(r4(t, a, 'B')) for a in A],
                                            ["rotation fine-tune, blank side"] + [pc(val(V42, t, 'rot', a, 'B')) for a in A], ["stock `ink_9um`, blank side"] + [pc(val(V42, t, 'base', a, 'B')) for a in A]])
    g = {t: r4(t, 45, 'B') / max(r4(t, 0, 'B'), 1e-9) for t, _ in TX}
    W(f"- **On PHerc. 0211, Reader V4 is the cleanest model here at every angle.** It calls {pc(r4('0211', 0, 'B'))} level and {pc(r4('0211', 45, 'B'))} at 45 degrees, against {pc(val(V42, '0211', 'rot', 0, 'B'))} and {pc(val(V42, '0211', 'rot', 45, 'B'))} for the rotation fine-tune.")
    W(f"  On PHerc. 0343 it is cleaner at 0 and 15 degrees and about level with the rotation fine-tune at 30 and 45 ({p1(r4('0343', 30, 'B'))} and {p1(r4('0343', 45, 'B'))} per cent against {p1(val(V42, '0343', 'rot', 30, 'B'))} and {p1(val(V42, '0343', 'rot', 45, 'B'))}).")
    W(f"- **Tilt still raises its false ink.** From level to 45 degrees its blank-side ink grows {g['0211']:.1f} times on PHerc. 0211 and {g['0343']:.1f} times on PHerc. 0343 ({pc(r4('0343', 0, 'B'))} to {pc(r4('0343', 45, 'B'))}). The config stored in its checkpoint")
    W("  names the `default` augmentation preset, the same name as the stock model's. I have not read its training code, so I do not know which turns it trained with.")
    W("- **PHerc. 0343 may not be a held-out text for Reader V4.** Its stored training list has six segments of a scroll it names `0343P`, and its model card shows the PHerc. 0343 line without calling it never-seen,")
    W("  as it does for its other two examples. PHerc. 0211 is not in that list.")
    W("- **How it was read.** By the pinned commit's reader, not the author's `koine_machines` command. Its config names a training loss the pinned commit does not know, so that one entry, unused when reading,")
    W("  was replaced by the stock one. No weight changed (checksum over all weights before and after in [`results/adopt_rv4.log`](results/adopt_rv4.log))."); W("")
    W("So the any-angle turn is tested here on `ink_9um` only. Whether it would lower Reader V4's remaining tilt effect is not tested."); W("")

# ---------------------------------------------------------------- labelled test
if T42:
    S = T42['surfaces']; tv = lambda T, s, m, a, k: T['table'][s][m][str(a)][k]
    W("## Three more scrolls, with hand labels"); W("")
    W("Five public hand-labelled surfaces on PHerc. 0841, PHerc. 0009B and PHerc. 0500P2 (label set `20260918`). None is in the")
    W("fine-tune, and none of these scrolls is in the training list stored in the stock checkpoint (PHerc. 0139, 0814, 1667 and Paris 4).")
    W("Here the image stack is turned in its own plane, the model reads it, and the ink map is turned back and scored against the hand labels. That is a different operation from turning")
    W("the mesh, and it resamples the image once, so read these numbers as a second kind of evidence, not as a repeat of the first."); W("")
    W("AUC of the ink map against the hand labels, written side, fine-tune seed 42:"); W("")
    table(["Surface", "Model"] + [f"{a}°" for a in A], [[f"{T42['scroll'][s].replace('PHerc', 'PHerc. ')} `{s}`", n] + [f"{tv(T42, s, m, a, 'auc_ink_vs_blank'):.2f}" for a in A]
                                                        for s in S for m, n in (('base', 'stock'), ('ctl', 'control'), ('rot', 'rotation'))])
    W("Share of hand-labelled blank the model calls ink:"); W("")
    table(["Surface", "Model"] + [f"{a}°" for a in A], [[f"`{s}`", n] + [pc(tv(T42, s, m, a, 'share_ge128_on_blank')) for a in A] for s in S for m, n in (('base', 'stock'), ('ctl', 'control'), ('rot', 'rotation'))])
    W("![five labelled surfaces](figures/turn_seed42.png)"); W("")
    c = T42['counts']
    W(f"- Against the **control**, the rotation arm has the higher AUC on {c['AUC|control']['tilted']} of 10 tilted comparisons (by {c['AUC|control']['dmin']:.2f} to {c['AUC|control']['dmax']:.2f}) and calls less blank ink on {c['blank called ink|control']['tilted']} of 10.")
    W(f"- Against the **stock model**, it has the higher AUC on {c['AUC|stock']['tilted']} of 10 tilted comparisons and on {c['AUC|stock']['level']} of 5 at level. It calls less blank ink on {c['blank called ink|stock']['tilted']} of 10 tilted.")
    W("- AUC falls as the stack is turned for every model, the rotation arm included.")
    W("- At level both fine-tunes are behind the stock model. Three thousand steps on PHerc. 0139 alone pulled them towards that scroll.")
    W(""); W("![the same window on each surface, level and at 45 degrees](figures/turn_seed42_a45.png)"); W("")
    W("One window per surface, chosen by a rule before any model was read: the 1024 × 1536 window holding the most labelled ink.")
    W("The same window in every column. Whether a map shows the labelled letters is for a person to judge."); W("")
    if T43:
        c3 = T43['counts']; ck = T43.get('checks', {})
        W("### Second seed, and two checks of the measurement"); W("")
        W("The labelled test was run again with the seed-43 fine-tunes. The rule, written before the run: it repeats if the rotation arm's")
        W("AUC is above the control's on at least 8 of the 10 tilted comparisons."); W("")
        W(f"- Rotation above control on **{c3['AUC|control']['tilted']} of 10** (by {c3['AUC|control']['dmin']:.2f} to {c3['AUC|control']['dmax']:.2f}): **{'it repeats' if T43.get('replicates_rule_8_of_10') else 'it does not repeat'}**.")
        W(f"- Rotation above the stock model on {c3['AUC|stock']['tilted']} of 10 tilted and {c3['AUC|stock']['level']} of 5 at level.")
        if 'quarter_turn' in ck: W(f"- **Quarter-turn check.** An exact 90 degree turn resamples nothing, and the stock model was trained with quarter turns, so its AUC should not move. It stays within 0.03 on {ck['quarter_turn']['within']} of 5 surfaces: {'pass' if ck['quarter_turn']['passed'] else '**fail**, so the labelled test cannot separate the angle from my turn-and-turn-back chain'}.")
        if 'there_and_back' in ck:
            lost = ck['there_and_back']['stock_loses_more_than_0_03_on']
            W(f"- **There-and-back check.** The stack turned 45 degrees and turned back is level again but resampled twice. The stock model loses more than 0.03 AUC on {'no surface, so resampling alone does not explain the fall with angle' if not lost else ', '.join('`' + x + '`' for x in lost) + ', so on those surfaces part of the fall with angle is resampling and not the angle'}.")
        if all(str(x) in T43['table'][S[0]]['base'] for x in (90, 360)):
            rr = lambda m, x: [tv(T43, sf, m, x, 'r_with_own_level') for sf in S]; rng = lambda v: f"{min(v):.2f} to {max(v):.2f}" if f"{min(v):.2f}" != f"{max(v):.2f}" else f"about {min(v):.2f}"
            W(f"- **What the quarter turn still changes.** AUC holds, but the map is not the same map: its correlation with the model's own level map at 90 degrees is {rng(rr('base', 90))} for the stock model, "
              f"{rng(rr(T43['ctl'], 90))} for the control and {rng(rr(T43['rot'], 90))} for the rotation arm. There and back it is {rng(rr('base', 360))} for the stock model, so the turning code is not the reason. "
              "I have no explanation for this yet, and it is reported, not used in any rule.")
        if 'repeat' in ck: W(f"- **Repeat check.** The stock model's {ck['repeat']['rows']} rows against the first run: largest AUC difference {ck['repeat']['max_auc_diff']:.4f}.")
        W(""); table(["Surface", "Model"] + [f"{a}°" for a in A], [[f"`{s}`", n] + [f"{tv(T43, s, m, a, 'auc_ink_vs_blank'):.2f}" for a in A] for s in S for m, n in (('base', 'stock'), (T43['ctl'], 'control, seed 43'), (T43['rot'], 'rotation, seed 43'))])
        W("![five labelled surfaces, seed 43](figures/turn_seed43.png)"); W("")

# ---------------------------------------------------------------- limits
# ---------------------------------------------------------------- side probe without a mesh (one block)
S3 = os.path.join(root, 'results', 's3d')
def s3(run, b):
    f = os.path.join(S3, run, b, 'score.json')
    if not os.path.exists(f): return None
    d = {x['direction']: x for x in json.load(open(f))['blocks']}; return dict(r=d['reverse']['r_with_standard_reverse'], w=d['reverse']['share128'], bk=d['forward']['share128'])
P3 = {(m, fr): s3(run, b) for m, run in (('stock', 'probe2'), ('control', 'probe2_ctl'), ('rotation', 'probe2_rot')) for fr, b in (('A', 'b0'), ('B', 'b1'))}
PC = s3('probe3', 'b0')
if all(P3.values()):
    W("## A side probe: one block read without a mesh"); W("")
    W("A reader that works on a block of the scan, with no mesh, cannot know which way the text runs on the sheet. So it meets tilted text all the time, which is where a tilt-tolerant model should matter.")
    W("I tried that on one block of PHerc. 0343, 256 voxels a side, holding part of letter 5. The block is cut into stacks of planes along the sheet's normal, each stack is read by the ordinary reader,")
    W("the result is written back into the block, and it is compared on the held-out mesh with the ordinary read of the same pixels. The sheet normal is taken from the mesh in both frames below, so this tests the readers. It is not a method."); W("")
    W("- **Frame A:** text rows level."); W("- **Frame B:** \"up\" is the scroll's long axis projected onto the sheet, which is all a method without a mesh could know. It leaves the text 12 to 21 degrees off level (median 17)."); W("")
    rows = []
    for fr in 'AB':
        for m in ('stock', 'control', 'rotation'):
            v = P3[(m, fr)]; rows.append([f"frame {fr}", m, f"{v['r']:+.2f}", f"{100 * v['w']:.0f}%", f"{100 * v['bk']:.0f}%"])
    if PC: rows.append(["frame C (normals from the block alone)", "stock", f"{PC['r']:+.2f}", f"{100 * PC['w']:.0f}%", f"{100 * PC['bk']:.0f}%"])
    table(["Frame", "Model", "r with the ordinary read", "called ink, written layer order", "called ink, blank layer order"], rows)
    rB, cB, sB, sA = P3[('rotation', 'B')], P3[('control', 'B')], P3[('stock', 'B')], P3[('stock', 'A')]
    ok = rB['bk'] <= 0.5 * cB['bk'] and rB['r'] >= cB['r'] - 0.05
    W(f"- **By the rule written before either fine-tune read the block: {'the rotation fine-tune helps here' if ok else 'no help shown'}.** The bar was half the control's blank-order ink in frame B. The rotation arm calls {100 * rB['bk']:.0f}% and the control {100 * cB['bk']:.0f}%.")
    W(f"- The rotation arm does beat its control in frame B (r {rB['r']:+.2f} against {cB['r']:+.2f}). The stock model has the least blank-order ink in both frames.")
    W(f"- Losing the text direction costs the stock model too: r falls from {sA['r']:+.2f} to {sB['r']:+.2f} and blank-order ink rises from {100 * sA['bk']:.0f}% to {100 * sB['bk']:.0f}%.")
    W(f"- Both fine-tunes call far more blank-order ink than the stock model even with the text level ({100 * P3[('rotation', 'A')]['bk']:.0f}% and {100 * P3[('control', 'A')]['bk']:.0f}% against {100 * sA['bk']:.0f}%). On these plane stacks the short fine-tune cost more than it did on rendered surfaces.")
    if PC:
        short = PC['r'] < sB['r'] - 0.1
        W(f"- Frame C takes the sheet normal from a local structure tensor of the block, with no mesh, and reads on a fixed grid of positions. Its two settings were picked on this same block against the mesh (median error 4.4 degrees at eleven points).")
        W(f"  Even so it agrees with the ordinary read at only r {PC['r']:+.2f}, against {sB['r']:+.2f} for frame B. " + ("So a simple estimate of the sheet's direction and position is not enough here. A mesh-free reader of this kind needs a real surface estimate first." if short else "So the block alone gets close to the mesh-normal frame here."))
    W("- The ordinary read used for r is the stock model's, so the stock rows have a head start on r. The blank-order column does not depend on it.")
    W("- One block and one letter. An example, not a rate. The rule and what had been seen when it was written are in the 08:34 IST section of [`prereg/PREREG.md`](prereg/PREREG.md)."); W("")

W("## What this does not show"); W("")
for s in ["**A full training run.** These are 3,000-step fine-tunes of a 75,000-step model, on one scroll. Whether training from scratch with any-angle turns removes the rest of the failure is not tested here.",
          "**A better reader.** At level, on scrolls outside the fine-tune, the stock model is ahead of both fine-tunes. Do not swap these checkpoints in for `ink_9um`.",
          "**Angles beyond the two texts and five surfaces above.** Two known texts, mesh-turned; five labelled surfaces, image-turned.",
          "**Villa's main branch.** The patch is against commit `0fb38c45`. Main now builds augmentation from `vc_reader.transforms`; the option is not ported.",
          "**Letters.** Every number here is a share of pixels or an AUC. None of it says a person can read more text. The pictures are there for people to judge.",
          "**The `validation.zarr` arrays** that ship with the hand labels are not used; their meaning is not documented, so scoring uses the supervision mask only."] + \
         ([f"**A fixed size of effect.** How far the false ink falls depends on the seed and on when the fine-tune is stopped. Over the four pairs of checkpoints read here, the \"half or less\" bar is met on {hs['1,000']}, {hs['2,000']}, {hs['3,000']} and {n43} of 4. Two seeds are a small sample; I give no error bars."] if (V43 and VS1 and VS2) else []) + \
         ([] if V43 else ["**A second seed.** Not run yet."]) + ([] if VR4 else ["**Reader V4** on the same renders. Not read yet."]):
    W(f"- {s}")
W("")

# ---------------------------------------------------------------- again / files
W("## Doing it again"); W("")
W("```bash"); W("git clone https://github.com/ScrollPrize/villa && cd villa && git checkout 0fb38c45b488e192566ea83ae36369cb6db92652")
W("git apply /path/to/augmentation.patch"); W("cd vesuvius && uv sync --frozen --extra models")
W("# control:   FL_ANY_ANGLE unset      rotation:   FL_ANY_ANGLE=0.7")
W("FL_ANY_ANGLE=0.7 uv run python -m vesuvius.ink_detection.training.train results/train_rot.json"); W("```"); W("")
W("[`results/train_ctl.json`](results/train_ctl.json) and [`results/train_rot.json`](results/train_rot.json) are the two training configs as run (paths are the Kaggle ones).")
W("The tilt renders are made as in [levelling](../levelling/README.md); the two scorers are `levelling/known_row_eval.py` and `levelling/reference_map_eval.py`.")
W("[`scripts/judge.py`](scripts/judge.py) applies the frozen rules to their logs and prints the verdict above:"); W("")
W("```bash"); W("python3 scripts/judge.py results/scores_main"); W("python3 scripts/judge_turn.py results/turn_seed42.csv"); W("```"); W("")
W("The `scripts/*_template.py` files are the Kaggle kernels exactly as they ran. They fetch my renders through private links, so they are a record of what ran more than a one-command rerun."); W("")
W("## Files"); W("")
os.makedirs(OUT, exist_ok=True)
for d in ('figures', 'results', 'prereg', 'scripts'): os.makedirs(os.path.join(OUT, d), exist_ok=True)
def cp(src, dst):
    if os.path.exists(src): shutil.copy(src, os.path.join(OUT, dst)); return True
    return False
K = os.path.join(root, 'run', 'kaggle', 'out', 'fl-rot-main', 'out')
cp(os.path.join(K, 'augmentation.patch'), 'augmentation.patch')
for f in ('regtest_on.json', 'regtest_off.json', 'train_ctl.json', 'train_rot.json', 'aug_samples_ctl.png', 'aug_samples_rot.png'): cp(os.path.join(K, f), 'results/' + f)
for f in ('train_ctlb.json', 'train_rotb.json'): cp(os.path.join(K2, f), 'results/' + f)
for f in ('regtest_on.json', 'regtest_off.json'): cp(os.path.join(K2, f), 'results/seed43_' + f)
shutil.copytree(os.path.join(RES, 'scores_main'), os.path.join(OUT, 'results', 'scores_main'), dirs_exist_ok=True)
for a, b in (('verdict_main.md', 'verdict_seed42.md'), ('verdict_main.json', 'verdict_seed42.json'), ('verdict_seed43.md', 'verdict_seed43.md'), ('verdict_seed43.json', 'verdict_seed43.json'),
             ('verdict_step01000.md', 'verdict_step01000.md'), ('verdict_step02000.md', 'verdict_step02000.md'), ('verdict_rv4.md', 'verdict_rv4.md'),
             ('turn/turn_seed42.csv', 'turn_seed42.csv'), ('turn/turn_seed42.md', 'turn_seed42.md'), ('turn/turn_seed43.csv', 'turn_seed43.csv'), ('turn/turn_seed43.md', 'turn_seed43.md')):
    cp(os.path.join(RES, a), 'results/' + b)
if os.path.isdir(os.path.join(RES, 'scores_rv4')): shutil.copytree(os.path.join(RES, 'scores_rv4'), os.path.join(OUT, 'results', 'scores_rv4'), dirs_exist_ok=True)
cp(os.path.join(root, 'run', 'kaggle', 'out', 'fl-rot-v4', 'out', 'logs', 'adopt_rv4.log'), 'results/adopt_rv4.log')
if os.path.isdir(os.path.join(RES, 'scores_rep')): shutil.copytree(os.path.join(RES, 'scores_rep'), os.path.join(OUT, 'results', 'scores_rep'), dirs_exist_ok=True)
os.makedirs(os.path.join(OUT, 'results', 's3d'), exist_ok=True)
for run in ('probe1', 'probe2', 'probe2_ctl', 'probe2_rot', 'probe3'):
    for bb in ('', 'b0', 'b1'):
        cp(os.path.join(root, 'results', 's3d', run, bb, 'score.json'), f"results/s3d/{run}{'_' + bb if bb else ''}_score.json")
for f in ('probe_template.py', 'push_probe.py', 'table.py'): cp(os.path.join(root, 'run', 's3d', f), 'scripts/s3d_' + f)
figs = [f for f in ('tilt_main.png', 'k343_before_after.png', 'tilt_seed43.png', 'turn_seed42.png', 'turn_seed42_a45.png', 'turn_seed42_a30.png', 'turn_seed43.png', 'turn_seed43_a45.png') if cp(os.path.join(RES, 'figures', f), 'figures/' + f)]
for f in ('PREREG.md', 'PREREG.md.sha256'): cp(os.path.join(here, f), 'prereg/' + f)
for f in ('train_template.py', 'make_cfg.py', 'push.py', 'turn_template.py', 'push_turn.py', 'score_template.py', 'push_score.py', 'score_k343.sh', 'judge.py', 'judge_turn.py', 'chart_tilt.py', 'chart_turn.py',
          'figure_k343.py', 'figure_turn.py'): cp(os.path.join(here, f), 'scripts/' + f)
_src = open(os.path.join(here, 'build_release.py')).read(); _cut = _src.find('# ' + '-' * 64 + ' the form' + ' text')   # the copy in the folder stops before the private drafts
open(os.path.join(OUT, 'scripts', 'build_release.py'), 'w').write((_src[:_cut].rstrip() + '\n') if _cut > 0 else _src)
ck = [(f, os.path.join(K, 'ckpt', f)) for f in ('ctl_ckpt_003000.pth', 'rot_ckpt_003000.pth')] + [(f + ' (seed 43)', os.path.join(K2, 'ckpt', f)) for f in ('ctlb_ckpt_003000.pth', 'rotb_ckpt_003000.pth')]
table(["File", "What it is"], [["`augmentation.patch`", "the change, against villa `0fb38c45`"], ["`prereg/`", "the frozen rules, the dated additions, and a checksum and time for each state of the file"],
                               ["`results/scores_main/`", "the two scorers' logs for the first run, as written by the kernel"], ["`results/verdict_*.md`", "`judge.py` output: tables, each rule with its numbers, the verdict"],
                               ["`results/turn_*.csv`", "the labelled test, one row per surface, model, side and angle"], ["`figures/`", "the charts and the side-by-side pictures"], ["`scripts/`", "everything that produced the above"]])
W("Checkpoints (138 MB each, not in this folder):"); W("")
table(["File", "sha256"], [[f"`{n}`", f"`{sha(p)}`"] for n, p in ck if os.path.exists(p)])
missing = [n for n, v in (('second seed', V43), ('earlier checkpoints', VS1 and VS2), ('Reader V4', VR4), ('labelled test', T42), ('labelled test, second seed', T43)) if not v]
open(os.path.join(OUT, 'README.md'), 'w').write('\n'.join(L) + '\n')
print('wrote', os.path.join(OUT, 'README.md'), len(L), 'lines; figures', figs, '; sections left out:', missing if missing else 'none')
