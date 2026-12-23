"""judge_turn.py <turn.csv> [--ctl ctl] [--rot rot] [--rule] [--first first_run.csv] [--md out.md] [--json out.json]

--rule applies the 8-of-10 rule of the 07:20 IST PREREG section (second seed only; the first run was seen before the rule).

The labelled test (turn_template.py): five hand-labelled surfaces on scrolls outside the fine-tune, image stack turned,
ink map turned back, scored against the hand labels. Written face = the side on which the stock model at level agrees
with the labels best. Prints the tables, the counts the dated PREREG sections name, and (when the csv has them) the
evaluator checks: 90 = exact quarter turn, 360 = turned 45 degrees and back, and a repeat of the stock rows against
an earlier run. It reads numbers only."""
import csv, json, sys
src = sys.argv[1]; opt = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
CTL, ROT = opt('--ctl', 'ctl'), opt('--rot', 'rot'); out = []
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); out.append(s)
def load(p):
    R = list(csv.DictReader(open(p))); side = {}
    for r in R:
        if r['model'] == 'base' and int(r['angle']) == 0: side.setdefault(r['surface'], []).append((float(r['auc_ink_vs_blank']), r['side']))
    side = {s: max(v)[1] for s, v in side.items()}; surf = []
    for r in R:
        if r['surface'] not in surf: surf.append(r['surface'])
    return {(r['surface'], r['model'], int(r['angle']), 'W' if r['side'] == side[r['surface']] else 'B'): r for r in R}, surf, {r['surface']: r['scroll'] for r in R}, side
D, S, SCROLL, SIDE = load(src); MODELS = [m for m in ('base', CTL, ROT) if any(k[1] == m for k in D)]; ANG = sorted({k[2] for k in D}); A4 = [a for a in ANG if a <= 45]
g = lambda s, m, a, col, side='W': float(D[(s, m, a, side)][col])
NAME = {'base': 'stock', CTL: 'control', ROT: 'rotation'}
P(f"rows {len(D)}; surfaces {S}; models {MODELS}; angles {ANG}; written side {SIDE}")
for col, title, f in (('auc_ink_vs_blank', 'AUC against the hand labels, written face', lambda x: f"{x:.3f}"), ('dice_at_128', 'Dice at 128, written face', lambda x: f"{x:.3f}"),
                      ('share_ge128_on_blank', 'hand-labelled blank called ink (128+), written face, %', lambda x: f"{100 * x:.1f}"),
                      ('share_ge128_on_ink', 'hand-labelled ink called ink (128+), written face, %', lambda x: f"{100 * x:.1f}"),
                      ('r_with_own_level', "Pearson r with the model's own level map, written face", lambda x: f"{x:.3f}")):
    P(f"\n{title}"); P("| surface | model | " + " | ".join(f"{a}°" for a in A4) + " |"); P("|---|---|" + "---|" * len(A4))
    for s in S:
        for m in MODELS: P(f"| {s} | {NAME[m]} | " + " | ".join(f(g(s, m, a, col)) for a in A4) + " |")
P("\nBlank face (the other layer order): share of the labelled-ink pixels called ink (128+), %")
P("| surface | model | " + " | ".join(f"{a}°" for a in A4) + " |"); P("|---|---|" + "---|" * len(A4))
for s in S:
    for m in MODELS: P(f"| {s} | {NAME[m]} | " + " | ".join(f"{100 * g(s, m, a, 'share_ge128_on_ink', 'B'):.1f}" for a in A4) + " |")
J = dict(source=src, ctl=CTL, rot=ROT, surfaces=S, scroll=SCROLL, angles=ANG, counts={}, checks={})
if CTL in MODELS and ROT in MODELS and 30 in ANG and 45 in ANG:
    P("\nCounts on the written face (5 surfaces x 30°, 45° = 10 comparisons; level = 5)")
    for name, col, better in (('AUC', 'auc_ink_vs_blank', lambda x, y: x > y), ('blank called ink', 'share_ge128_on_blank', lambda x, y: x < y)):
        for other in (CTL, 'base'):
            w = [(s, a) for s in S for a in (30, 45) if better(g(s, ROT, a, col), g(s, other, a, col))]; lv = [s for s in S if better(g(s, ROT, 0, col), g(s, other, 0, col))]
            d = [g(s, ROT, a, col) - g(s, other, a, col) for s in S for a in (30, 45)]
            P(f"  {name}: rotation better than {NAME[other]} on {len(w)} of 10 tilted (difference {min(d):+.3f} to {max(d):+.3f}), {len(lv)} of 5 at level")
            J['counts'][f"{name}|{NAME[other]}"] = dict(tilted=len(w), level=len(lv), dmin=min(d), dmax=max(d))
    n = J['counts']['AUC|control']['tilted']
    if '--rule' in sys.argv: P(f"  Rule (07:20 IST section, second seed only): replicates if rotation's AUC is above control's on at least 8 of 10 -> {n} of 10: {'YES' if n >= 8 else 'NO'}")
    if '--rule' in sys.argv: J['replicates_rule_8_of_10'] = n >= 8
if 90 in ANG:
    P("\nEvaluator check, exact quarter turn: written-face AUC at 90° minus AUC at level")
    for m in MODELS: P(f"  {NAME[m]:9s} " + ", ".join(f"{s} {g(s, m, 90, 'auc_ink_vs_blank') - g(s, m, 0, 'auc_ink_vs_blank'):+.3f}" for s in S))
    ok = sum(abs(g(s, 'base', 90, 'auc_ink_vs_blank') - g(s, 'base', 0, 'auc_ink_vs_blank')) <= 0.03 for s in S)
    P(f"  Rule: stock within 0.03 on at least 4 of 5 surfaces -> {ok} of 5: {'PASS' if ok >= 4 else 'FAIL'}"); J['checks']['quarter_turn'] = dict(within=int(ok), passed=bool(ok >= 4))
    P("  r with own level map at 90°: " + "; ".join(f"{NAME[m]} " + ", ".join(f"{g(s, m, 90, 'r_with_own_level'):.2f}" for s in S) for m in MODELS))
if 360 in ANG:
    P("\nEvaluator check, there and back (turned 45° and back, level again, resampled twice): AUC minus AUC at level")
    for m in MODELS: P(f"  {NAME[m]:9s} " + ", ".join(f"{s} {g(s, m, 360, 'auc_ink_vs_blank') - g(s, m, 0, 'auc_ink_vs_blank'):+.3f}" for s in S))
    lost = [s for s in S if g(s, 'base', 0, 'auc_ink_vs_blank') - g(s, 'base', 360, 'auc_ink_vs_blank') > 0.03]
    P(f"  Stock loses more than 0.03 on: {lost if lost else 'no surface'}"); J['checks']['there_and_back'] = dict(stock_loses_more_than_0_03_on=lost)
    P("  blank called ink at level -> there and back, %: " + "; ".join(f"{NAME[m]} " + ", ".join(f"{100 * g(s, m, 0, 'share_ge128_on_blank'):.0f}->{100 * g(s, m, 360, 'share_ge128_on_blank'):.0f}" for s in S) for m in MODELS))
if opt('--first'):
    F, _, _, _ = load(opt('--first')); d = [abs(g(s, 'base', a, 'auc_ink_vs_blank') - float(F[(s, 'base', a, 'W')]['auc_ink_vs_blank'])) for s in S for a in A4 if (s, 'base', a, 'W') in F]
    P(f"\nRepeat check: stock rows against the first run, {len(d)} rows, largest AUC difference {max(d):.4f}"); J['checks']['repeat'] = dict(rows=len(d), max_auc_diff=max(d))
J['table'] = {s: {m: {str(a): {k: g(s, m, a, k) for k in ('auc_ink_vs_blank', 'dice_at_128', 'share_ge128_on_ink', 'share_ge128_on_blank', 'r_with_own_level')} for a in ANG} for m in MODELS} for s in S}
if opt('--md'): open(opt('--md'), 'w').write('\n'.join(out) + '\n')
if opt('--json'): json.dump(J, open(opt('--json'), 'w'), indent=1)
