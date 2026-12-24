# Any-angle turns in training, tested against the tilt failure of the 9 µm ink models

On a patch whose text rows sit 15 to 45 degrees off the image axes, the 9 µm ink models call ink where there is none
([levelling](../levelling/README.md), November 2026). Uri Kartoun named the likely cause in
[villa PR #2664](https://github.com/ScrollPrize/villa/pull/2664): training turns patches by quarter turns only. His remedy
works on the reading side: turn the render upright, read it, turn the result back.

This folder tests the other remedy, on the training side. Two fine-tunes of the public `ink_9um` model that differ in one
thing: one of them also turns each training patch by a random angle. Everything else is the same, including the seed.

Measured from 22 to 24 December 2026. The pass and fail rules were written down, with a checksum, before training.

## The short answer

- **It lowers the false ink under tilt in every comparison, with all three seeds.** On two texts with a known answer, tilted 30 and 45 degrees, the rotation-trained model calls ink on 12% to 26% of the
  letter area on the blank side of the sheet, where there is nothing to find. The control fine-tune calls 34% to 46%.
  That is 15 to 25 points lower in all 12 comparisons; the rotation arm's false ink is 33% to 63% of its control's.
- **By my own rules the first run is a partial pass.** The bar was "half the control's false ink or less". 3 of 4 comparisons clear it; the miss is PHerc. 0211 at 45 degrees, 23.2 per cent against a bar of 21.8.
- **A second seed does not repeat the pass.** With fine-tune seed 43, 2 of 4 comparisons clear the bar and nothing is lost at level. The rule for "it repeats" was 3 of 4, so by that rule it does not.
- **A third seed clears the bar on 3 of 4**, and the level check holds. Over the three seeds, 8 of 12 comparisons reach "half or less": the fall is there every time, the size of it is not always what I asked for.
  At the earlier checkpoints of the same runs (1,000 and 2,000 steps) the level check fails in 4 of 6 pairs: part-way through, the rotation arm calls more ink at level than the rule allows.
- **It is not a full fix.** The rotation-trained model's false ink still rises with tilt (6% level to 14% at 45 degrees on PHerc. 0343, 9% to 23% on PHerc. 0211).
  Reading upright with the stock model is still cleaner on the blank face.
- **On hand labels from three other scrolls, it beats the control under tilt on 10 of 10 comparisons with each of 3 seeds, and the stock model on 5 of 10 comparisons with each of 3 seeds.**
  A 3,000-step fine-tune on one scroll costs accuracy on other scrolls, and at level the stock model is ahead on 5 of 5 surfaces.
- **Reader V4 is already cleaner than either fine-tune.** On PHerc. 0211, which is not in its training list, it calls 3% of the letter area on the blank side level and 8% at 45 degrees. Its false ink still grows with tilt, from a lower start.
- **Ported to villa's current main, the change lowers false ink under tilt in 8 of 8 comparisons over two seeds, by 13 to 21 points; the level check passes on 2 of 4.**
  By the rule written before each run, the first pair trained there does not reproduce the effect and the second does. The level check failed with one seed of two.
- **So this is a recommendation, not a new reader.** Put any-angle turns in the augmentation of the next full training run, and check the level render when you do: on main the level check passed with one seed of two.
  The checkpoints here are evidence for that. They are not meant to replace `ink_9um`.

## The change

One transform ahead of the existing mirrors and quarter turns: with probability 0.7, turn the 3D patch in its own plane by
a uniform angle between -45 and +45 degrees. The quarter turns that follow make that every angle. The label and the
supervision mask turn with the image. What falls outside the source patch is zero in the image and unsupervised in the mask.

It is 17 added lines in `vesuvius/src/vesuvius/ink_detection/data/augmentations.py`, switched on by an environment variable
so that the control arm runs the same file: [`augmentation.patch`](augmentation.patch), against villa commit `0fb38c4`.

Before training, a test checked that the label stays on the image after the transform (overlap 0.997 or more on 60 draws; 0.996 or more when the same test ran again before the second-seed run),
and that with the switch off no patch is turned: [`results/regtest_on.json`](results/regtest_on.json), [`results/regtest_off.json`](results/regtest_off.json).

### The same change on villa's current main

Villa's main branch has since moved ink training onto `vc_reader.transforms`. There the change is one `Affine` transform, added as a new
preset called `default_any_angle`: [`port/main_port.patch`](port/main_port.patch), against main at `ecd2c46e` (23 Dec 2026). It touches four files:
the preset, the config's list of allowed presets, one line of the docs, and a test.

I built `vc_reader` from that commit on a CPU machine and ran the patch against it. The job is [`port/port_test_template.py`](port/port_test_template.py)
and its output is [`port/port_test.json`](port/port_test.json).

| Check | Result |
|---|---|
| The new preset is the default graph with one `Affine` ahead of it | yes |
| The `default` preset gives the same output before and after the patch | bit-identical on 60 of 60 seeds |
| Image, label and supervision mask turn together | label and image agree on 99.97% or more of the supervised voxels, over 40 seeds; 83% or more of the patch stays supervised |
| How often it turns | 291 of 400 draws (0.73; the setting is 0.7) |
| The angles | -44.2 to +44.5 degrees; a Kolmogorov-Smirnov test against a uniform spread gives p = 0.88 |
| Scale and depth | two markers 60 voxels apart stay 60.0 voxels apart; every depth slice turns alike |
| Villa's own tests for this file, with the patch applied | 2 passed (the existing default-graph test and the one the patch adds) |
| Villa's whole `tests/ink_detection` folder, with the patch applied | 430 passed, 8 skipped, 0 failed (main's own lockfile, Python 3.14, CPU; the slow and network tests are left out, as in villa's CI) |
| The settings stored in the public `ink_9um` checkpoint, read by main's config code with the new preset | accepted |

A first version of the angle check read the angle from sharp stripes, and its spread leaned to large angles. I took that to be the estimator and
not the transform, and measured again from two marker points, which is exact; that is the row above, and it agrees with a uniform spread.
The first version's output is kept in [`port/port_test_stripes.json`](port/port_test_stripes.json).

Every result in the next four sections comes from the patch against `0fb38c4`, which uses the older augmentation library. The port is different code that turns a patch
about the same axis, by the same range of angles, with the same probability. A matched pair was then trained with the port itself:
[A pair trained on villa's current main](#a-pair-trained-on-villas-current-main).
The tests above are villa's ink tests only, run in [`port/main_env_template.py`](port/main_env_template.py); the rest of villa's suite was not run.

## The test

|  | Control | Rotation |
|---|---|---|
| Start | `scrollprize/ink_9um`, `hybrid_3d2d-seed42/step-075000.pth` | the same |
| Augmentation | stock | stock, plus the any-angle turn (p = 0.7) |
| Training data | the five public 9.362 µm labelled segments of PHerc. 0139 (w035, w039, w040, w041, w044), 5,786 patches | the same |
| Schedule | 3,000 steps, batch 64, SGD, learning rate 0.002 (a fifth of the original), seed 42 | the same |
| Code | villa commit `0fb38c45` | the same, with the switch on |

Both arms ran side by side on one free Kaggle session (two T4 cards, 224 minutes).

The test renders are the tilt series from the levelling write-up. The mesh itself is turned 0, 15, 30 and 45 degrees and
rendered with `vc_render_tifxyz`; no image is rotated. Two texts with a known answer:

- **PHerc. 0343**, my own grown patch over Erwin Nieuwlaar's 18 published letter boxes.
- **PHerc. 0211**, three lines from the winning submission's reference map.

Each render is read in both layer orders. One order shows the written face. The other shows the back of the same sheet, where
there is nothing to find, so anything a model calls ink inside the letter shapes there is false.

The rules, frozen before any ink map existed, are in [`prereg/PREREG.md`](prereg/PREREG.md). Later additions are dated sections
at the bottom of that file; each has its own checksum and time in [`prereg/PREREG.md.sha256`](prereg/PREREG.md.sha256).

## What happened

Share of the known-ink pixels each model calls ink (128 or more out of 255), fine-tune seed 42, step 3,000.

**PHerc. 0343**

| Degrees off level | 0 | 15 | 30 | 45 |
|---|---|---|---|---|
| stock `ink_9um` seed 42, written side | 18% | 28% | 45% | 50% |
| stock `ink_9um` seed 42, blank side | 3% | 8% | 27% | 26% |
| stock `ink_9um` seed 43, written side | 17% | 28% | 44% | 49% |
| stock `ink_9um` seed 43, blank side | 5% | 10% | 21% | 27% |
| control fine-tune, written side | 20% | 33% | 51% | 54% |
| control fine-tune, blank side | 6% | 14% | 37% | 36% |
| rotation fine-tune, written side | 26% | 30% | 34% | 39% |
| rotation fine-tune, blank side | 6% | 6% | 12% | 14% |

**PHerc. 0211**

| Degrees off level | 0 | 15 | 30 | 45 |
|---|---|---|---|---|
| stock `ink_9um` seed 42, written side | 25% | 37% | 56% | 61% |
| stock `ink_9um` seed 42, blank side | 4% | 11% | 28% | 37% |
| stock `ink_9um` seed 43, written side | 28% | 38% | 59% | 65% |
| stock `ink_9um` seed 43, blank side | 6% | 13% | 35% | 43% |
| control fine-tune, written side | 31% | 39% | 59% | 63% |
| control fine-tune, blank side | 9% | 17% | 39% | 44% |
| rotation fine-tune, written side | 38% | 42% | 50% | 54% |
| rotation fine-tune, blank side | 9% | 13% | 18% | 23% |

![false ink and written-face ink at four angles](figures/tilt_main.png)

Two stock models that differ only in seed are 6 to 7 points apart on the blank side at worst. The gap between the control
and the rotation arm at 30 and 45 degrees is 20 to 25 points.

The control still shows the failure, so the fine-tune data alone did not cure it. The difference is the turn.

### The rules, and how it scored

| Rule | Bar | Measured against the bar, per cent | Result |
|---|---|---|---|
| P1 false ink when tilted, PHerc. 0343, 30° | rotation blank side ≤ half of control's | 12.3 vs 18.5 | pass |
| P1 false ink when tilted, PHerc. 0343, 45° | rotation blank side ≤ half of control's | 14.1 vs 18.0 | pass |
| P1 false ink when tilted, PHerc. 0211, 30° | rotation blank side ≤ half of control's | 18.5 vs 19.7 | pass |
| P1 false ink when tilted, PHerc. 0211, 45° | rotation blank side ≤ half of control's | 23.2 vs 21.8 | **fail** |
| P2 tilt no longer matters, PHerc. 0343, 30° | rotation blank side ≤ 2 × its level value + 2 points | 12.3 vs 13.8 | pass |
| P2 tilt no longer matters, PHerc. 0343, 45° | rotation blank side ≤ 2 × its level value + 2 points | 14.1 vs 13.8 | **fail** |
| P2 tilt no longer matters, PHerc. 0211, 30° | rotation blank side ≤ 2 × its level value + 2 points | 18.5 vs 20.0 | pass |
| P2 tilt no longer matters, PHerc. 0211, 45° | rotation blank side ≤ 2 × its level value + 2 points | 23.2 vs 20.0 | **fail** |
| G1 no harm at level, PHerc. 0343 | written side ≥ 0.8 × control's; blank side ≤ control's + 2 points | written 25.8 vs 16.2; blank 5.9 vs 7.7 | pass |
| G1 no harm at level, PHerc. 0211 | written side ≥ 0.8 × control's; blank side ≤ control's + 2 points | written 38.1 vs 24.6; blank 9.0 vs 10.9 | pass |
| G2 the written side is still read, PHerc. 0343, 30° | written minus blank ≥ 0.8 × the same at level | 21.8 vs 15.9 | pass |
| G2 the written side is still read, PHerc. 0343, 45° | written minus blank ≥ 0.8 × the same at level | 25.0 vs 15.9 | pass |
| G2 the written side is still read, PHerc. 0211, 30° | written minus blank ≥ 0.8 × the same at level | 31.4 vs 23.3 | pass |
| G2 the written side is still read, PHerc. 0211, 45° | written minus blank ≥ 0.8 × the same at level | 31.1 vs 23.3 | pass |

Success needed P1 on all four comparisons and G1. P1 holds on 3 of 4, G1 holds, P2 holds on 2 of 4, G2 on 4 of 4. **Verdict: partial.**

P2 is the rule that asks whether tilt has stopped mattering. It fails at 45 degrees on both texts. Tilt matters less, and it still matters.

![the same seven letters, three models, four angles](figures/k343_before_after.png)

The same seven PHerc. 0343 letters at four angles, written side, each map carried back to the level frame. One grey scale, no
per-panel stretch. Whether any of it reads as letters is for a person to judge, not for this table.

The usual summary numbers on PHerc. 0211, written side:

| Degrees off level | 0 | 15 | 30 | 45 |
|---|---|---|---|---|
| stock `ink_9um` seed 42, correlation with the reference map | +0.39 | +0.36 | +0.25 | +0.22 |
| stock `ink_9um` seed 43, correlation with the reference map | +0.40 | +0.36 | +0.26 | +0.21 |
| control fine-tune, correlation with the reference map | +0.37 | +0.32 | +0.22 | +0.19 |
| rotation fine-tune, correlation with the reference map | +0.41 | +0.38 | +0.37 | +0.37 |
| stock `ink_9um` seed 42, AUC ink against blank | 0.78 | 0.82 | 0.89 | 0.84 |
| stock `ink_9um` seed 43, AUC ink against blank | 0.76 | 0.81 | 0.87 | 0.81 |
| control fine-tune, AUC ink against blank | 0.75 | 0.78 | 0.86 | 0.80 |
| rotation fine-tune, AUC ink against blank | 0.81 | 0.84 | 0.86 | 0.88 |

## A second seed

One run is one draw. Both arms were trained again with fine-tune seed 43, and the rule for "it repeats" was written before
that run existed: P1 on at least 3 of 4 comparisons, and G1 on both texts.

The seed is more than a label. In the trainer at the pinned commit it sets the order the patches are drawn in (`ink_detection/config.py` line 450 and
`training/samplers.py` line 315) and the global random state (`training/train.py` line 381). Everything else is the same as the first run:
the same patch, the same data, the same settings ([`results/train_ctlb.json`](results/train_ctlb.json), [`results/train_rotb.json`](results/train_rotb.json)).

**PHerc. 0343**, blank side

| Degrees off level | 0 | 15 | 30 | 45 |
|---|---|---|---|---|
| control, seed 42 | 6% | 14% | 37% | 36% |
| control, seed 43 | 6% | 13% | 34% | 34% |
| rotation, seed 42 | 6% | 6% | 12% | 14% |
| rotation, seed 43 | 7% | 7% | 15% | 16% |
| control, mean of two | 6% | 14% | 35% | 35% |
| rotation, mean of two | 6% | 6% | 14% | 15% |

**PHerc. 0211**, blank side

| Degrees off level | 0 | 15 | 30 | 45 |
|---|---|---|---|---|
| control, seed 42 | 9% | 17% | 39% | 44% |
| control, seed 43 | 7% | 15% | 36% | 39% |
| rotation, seed 42 | 9% | 13% | 18% | 23% |
| rotation, seed 43 | 9% | 13% | 20% | 24% |
| control, mean of two | 8% | 16% | 38% | 41% |
| rotation, mean of two | 9% | 13% | 20% | 24% |

| Rule, seed 43 | Measured vs bar, per cent | Result |
|---|---|---|
| P1, PHerc. 0343, 30° | 14.9 vs 16.8 | pass |
| P1, PHerc. 0343, 45° | 16.0 vs 17.1 | pass |
| P1, PHerc. 0211, 30° | 20.5 vs 17.9 | **fail** |
| P1, PHerc. 0211, 45° | 24.4 vs 19.4 | **fail** |
| G1, PHerc. 0343 | written 25.6 vs 15.7; blank 6.7 vs 8.1 | pass |
| G1, PHerc. 0211 | written 38.8 vs 23.0; blank 9.0 vs 9.1 | pass |

**It does not repeat**: P1 on 2 of 4, G1 holds (P2 on 1 of 4, G2 on 4 of 4).

Seed to seed, the same arm moves by up to 5 points (control) and 3 points (rotation) on the blank side; the two stock seeds by up to 7.
The control-to-rotation gap at 30 and 45 degrees is 20 to 25 points with seed 42 and 15 to 19 with seed 43, larger than the largest of those (7) in every comparison.

What repeats: the direction, in all 8 comparisons, and nothing lost at level. What does not: the bar of "half or less", met on 5 of 8.

![second seed](figures/tilt_seed43.png)

## A third seed

After the write-up went public, both arms were trained a third time, with fine-tune seed 44. What would be done with the result was written down first, in the
20:09 IST section of [`prereg/PREREG.md`](prereg/PREREG.md): the four rules are applied to this seed on its own; no outcome changes an earlier verdict; and the sentence
"lower in every comparison" stays in this write-up only if seed 44 is lower in all four tilted comparisons too.

**PHerc. 0343**, blank side

| Degrees off level | 0 | 15 | 30 | 45 |
|---|---|---|---|---|
| control, seed 42 | 6% | 14% | 37% | 36% |
| control, seed 43 | 6% | 13% | 34% | 34% |
| control, seed 44 | 7% | 15% | 38% | 40% |
| rotation, seed 42 | 6% | 6% | 12% | 14% |
| rotation, seed 43 | 7% | 7% | 15% | 16% |
| rotation, seed 44 | 8% | 8% | 14% | 16% |
| control, mean of three | 6% | 14% | 36% | 37% |
| rotation, mean of three | 7% | 7% | 14% | 15% |

**PHerc. 0211**, blank side

| Degrees off level | 0 | 15 | 30 | 45 |
|---|---|---|---|---|
| control, seed 42 | 9% | 17% | 39% | 44% |
| control, seed 43 | 7% | 15% | 36% | 39% |
| control, seed 44 | 9% | 18% | 42% | 46% |
| rotation, seed 42 | 9% | 13% | 18% | 23% |
| rotation, seed 43 | 9% | 13% | 20% | 24% |
| rotation, seed 44 | 9% | 14% | 20% | 26% |
| control, mean of three | 8% | 17% | 39% | 43% |
| rotation, mean of three | 9% | 13% | 20% | 24% |

| Rule, seed 44 | Measured vs bar, per cent | Result |
|---|---|---|
| P1, PHerc. 0343, 30° | 14.5 vs 18.9 | pass |
| P1, PHerc. 0343, 45° | 15.6 vs 19.9 | pass |
| P1, PHerc. 0211, 30° | 20.3 vs 20.9 | pass |
| P1, PHerc. 0211, 45° | 25.6 vs 22.8 | **fail** |
| P2, PHerc. 0343, 30° | 14.5 vs 17.8 | pass |
| P2, PHerc. 0343, 45° | 15.6 vs 17.8 | pass |
| P2, PHerc. 0211, 30° | 20.3 vs 20.8 | pass |
| P2, PHerc. 0211, 45° | 25.6 vs 20.8 | **fail** |
| G1, PHerc. 0343 | written 27.8 vs 17.2; blank 7.9 vs 8.7 | pass |
| G1, PHerc. 0211 | written 39.4 vs 24.2; blank 9.4 vs 10.7 | pass |
| G2, PHerc. 0343, 30° | 23.0 vs 15.9 | pass |
| G2, PHerc. 0343, 45° | 25.4 vs 15.9 | pass |
| G2, PHerc. 0211, 30° | 33.6 vs 24.0 | pass |
| G2, PHerc. 0211, 45° | 31.4 vs 24.0 | pass |

**Seed 44 on its own:** P1 on 3 of 4, G1 holds, P2 on 3 of 4, G2 on 4 of 4. By the first run's rule that is partial.

- **Direction.** With seed 44 the rotation arm is lower than its control in 4 of 4 tilted comparisons, by 19.9 to 24.2 points. So "lower in every comparison" stays.
- **Size.** Over the three seeds, 8 of 12 comparisons meet "half or less". The gap is 14.5 to 24.7 points; the rotation arm's false ink is 33% to 63% of its control's.
- **Spread.** Across the three seeds the same arm moves by up to 6.6 points (control) and 2.6 points (rotation) on the blank side, at any of the four angles.
- **Earlier verdicts.** Unchanged. Seed 42 stays a partial pass and seed 43 stays "does not repeat".

![third seed](figures/tilt_seed44.png)

### Every saved checkpoint

Each run saved a checkpoint at 1,000, 2,000 and 3,000 steps. All nine pairs (three seeds, three steps), read on the same eight renders, blank side.
Reported only: no checkpoint is chosen from this table and no test is attached to it.

| Seed | Step | PHerc. 0343 30° | PHerc. 0343 45° | PHerc. 0211 30° | PHerc. 0211 45° | Half or less | Lower |
|---|---|---|---|---|---|---|---|
| 42 | 1,000 | 13.6 vs 39.8 (+26.2) | 15.7 vs 38.9 (+23.2) | 15.9 vs 44.6 (+28.7) | 20.1 vs 50.3 (+30.2) | 4 of 4 | 4 of 4 |
| 42 | 2,000 | 17.2 vs 38.2 (+21.0) | 20.3 vs 37.7 (+17.4) ✗ | 24.3 vs 39.5 (+15.2) ✗ | 30.9 vs 44.3 (+13.4) ✗ | 1 of 4 | 4 of 4 |
| 42 | 3,000 | 12.3 vs 37.0 (+24.7) | 14.1 vs 36.0 (+21.9) | 18.5 vs 39.4 (+20.9) | 23.2 vs 43.6 (+20.4) ✗ | 3 of 4 | 4 of 4 |
| 43 | 1,000 | 20.1 vs 36.9 (+16.8) ✗ | 22.1 vs 36.9 (+14.8) ✗ | 27.4 vs 36.6 (+9.2) ✗ | 30.3 vs 42.1 (+11.8) ✗ | 0 of 4 | 4 of 4 |
| 43 | 2,000 | 19.6 vs 34.0 (+14.4) ✗ | 20.5 vs 35.1 (+14.6) ✗ | 25.7 vs 38.7 (+13.0) ✗ | 28.8 vs 40.0 (+11.2) ✗ | 0 of 4 | 4 of 4 |
| 43 | 3,000 | 14.9 vs 33.6 (+18.7) | 16.0 vs 34.2 (+18.2) | 20.5 vs 35.9 (+15.4) ✗ | 24.4 vs 38.9 (+14.5) ✗ | 2 of 4 | 4 of 4 |
| 44 | 1,000 | 13.2 vs 39.9 (+26.7) | 16.2 vs 42.0 (+25.8) | 20.5 vs 43.5 (+23.0) | 25.2 vs 48.1 (+22.9) ✗ | 3 of 4 | 4 of 4 |
| 44 | 2,000 | 18.0 vs 41.7 (+23.7) | 19.3 vs 42.7 (+23.4) | 24.4 vs 42.8 (+18.4) ✗ | 30.0 vs 48.0 (+18.0) ✗ | 2 of 4 | 4 of 4 |
| 44 | 3,000 | 14.5 vs 37.7 (+23.2) | 15.6 vs 39.8 (+24.2) | 20.3 vs 41.9 (+21.6) | 25.6 vs 45.5 (+19.9) ✗ | 3 of 4 | 4 of 4 |

Each cell: rotation arm's Bk against its control's, with the gap in points; ✗ marks a comparison that misses "half or less".
Over 9 pairs and 36 comparisons: the rotation arm is lower in 36, by 9.2 to 30.2 points; "half or less" is met in 18; the level check (G1) holds for 5 of 9 pairs.

Held against "half or less", the nine pairs give 4, 1, 3, 0, 0, 2, 3, 2 and 3 of 4 (in the order of the table). So where a run lands against that bar depends on the seed and on when it is stopped:
within one run, from one checkpoint to another, the rotation arm moves by up to 11 points and the control by up to 7. The smallest gap between the arms is 9.2 points, so not every gap is larger than that.

**The level check on the same nine pairs.** The rule (G1) allows the rotation arm, at level, the control's blank-side value plus 2 points. Blank side at level, per cent:

| Seed | Step | PHerc. 0343, rotation vs limit | PHerc. 0211, rotation vs limit | Level check |
|---|---|---|---|---|
| 42 | 1,000 | 6.9 vs 9.9 | 7.8 vs 14.2 | holds |
| 42 | 2,000 | 7.9 vs 8.0 | 11.8 vs 10.6 ✗ | **fails** |
| 42 | 3,000 | 5.9 vs 7.7 | 9.0 vs 10.9 | holds |
| 43 | 1,000 | 8.6 vs 7.6 ✗ | 11.9 vs 9.1 ✗ | **fails** |
| 43 | 2,000 | 10.7 vs 9.5 ✗ | 13.1 vs 10.6 ✗ | **fails** |
| 43 | 3,000 | 6.7 vs 8.1 | 9.0 vs 9.1 | holds |
| 44 | 1,000 | 6.9 vs 8.5 | 9.1 vs 11.4 | holds |
| 44 | 2,000 | 9.4 vs 9.6 | 11.6 vs 10.9 ✗ | **fails** |
| 44 | 3,000 | 7.9 vs 8.7 | 9.4 vs 10.7 | holds |

The level check holds at step 3,000 with 3 of 3 seeds and at 2 of the 6 earlier checkpoints. Every miss is on the blank side, by 0.7 to 2.8 points over the limit; the written side passes in all nine.
So part-way through the fine-tune the rotation arm often calls more ink at level than the rule allows, and by the last step, where the learning rate has reached zero, it does not. That reading was made after seeing the table; nothing here tests it.

## A pair trained on villa's current main

Everything above was trained and read at villa commit `0fb38c4` (August 2026). To see whether the port does the same job, both arms were trained once more
on main at `ecd2c46e`, with main's trainer and main's reader. The rule was written before the run: the 21:28 IST section of [`prereg/PREREG.md`](prereg/PREREG.md).

|  | Control | Rotation |
|---|---|---|
| Start | `scrollprize/ink_9um`, `hybrid_3d2d-seed42/step-075000.pth` | the same |
| `augmentation_preset` | `default` | `default_any_angle` |
| Training data and schedule | the same five PHerc. 0139 segments; 3,000 steps, batch 64, SGD, learning rate 0.002, fp16, seed 42 | the same |
| Code | villa main with [`port/main_port.patch`](port/main_port.patch) applied | the same tree |

The two training configs as run differ in that one value, the run description and the output folder:
[`port/train_ctl_main.json`](port/train_ctl_main.json), [`port/train_rot_main.json`](port/train_rot_main.json). Both arms ran on one free Kaggle session (two T4 cards, 157 minutes).
The kernel is [`port/train_main_template.py`](port/train_main_template.py).

**PHerc. 0343**, read by main's reader

| Degrees off level | 0 | 15 | 30 | 45 |
|---|---|---|---|---|
| stock `ink_9um` seed 42, written side | 18% | 28% | 45% | 50% |
| stock `ink_9um` seed 42, blank side | 3% | 8% | 27% | 26% |
| control, trained on main, written side | 21% | 31% | 47% | 51% |
| control, trained on main, blank side | 6% | 14% | 35% | 34% |
| rotation, trained on main, written side | 29% | 31% | 38% | 44% |
| rotation, trained on main, blank side | 9% | 8% | 16% | 17% |

**PHerc. 0211**, read by main's reader

| Degrees off level | 0 | 15 | 30 | 45 |
|---|---|---|---|---|
| stock `ink_9um` seed 42, written side | 25% | 37% | 56% | 61% |
| stock `ink_9um` seed 42, blank side | 4% | 11% | 28% | 37% |
| control, trained on main, written side | 28% | 37% | 55% | 59% |
| control, trained on main, blank side | 8% | 15% | 36% | 42% |
| rotation, trained on main, written side | 43% | 46% | 55% | 59% |
| rotation, trained on main, blank side | 11% | 16% | 23% | 27% |

![the pair trained on main](figures/tilt_mainbranch.png)

| Rule | Bar | Measured, per cent | Result |
|---|---|---|---|
| P1, PHerc. 0343, 30° | rotation blank side ≤ half of control's | 16.1 vs 17.4 | pass |
| P1, PHerc. 0343, 45° | rotation blank side ≤ half of control's | 16.6 vs 17.0 | pass |
| P1, PHerc. 0211, 30° | rotation blank side ≤ half of control's | 23.2 vs 18.1 | **fail** |
| P1, PHerc. 0211, 45° | rotation blank side ≤ half of control's | 27.0 vs 21.2 | **fail** |
| P2, PHerc. 0343, 30° | rotation blank side ≤ 2 × its level value + 2 points | 16.1 vs 19.4 | pass |
| P2, PHerc. 0343, 45° | rotation blank side ≤ 2 × its level value + 2 points | 16.6 vs 19.4 | pass |
| P2, PHerc. 0211, 30° | rotation blank side ≤ 2 × its level value + 2 points | 23.2 vs 24.8 | pass |
| P2, PHerc. 0211, 45° | rotation blank side ≤ 2 × its level value + 2 points | 27.0 vs 24.8 | **fail** |
| G1, PHerc. 0343 | written side ≥ 0.8 × control's; blank side ≤ control's + 2 points | written 28.6 vs 16.6; blank 8.7 vs 8.4 | **fail** |
| G1, PHerc. 0211 | written side ≥ 0.8 × control's; blank side ≤ control's + 2 points | written 42.9 vs 22.8; blank 11.4 vs 10.1 | **fail** |
| The port's own rule, PHerc. 0343, 30° | control minus rotation ≥ 10 points | 18.8 points | pass |
| The port's own rule, PHerc. 0343, 45° | control minus rotation ≥ 10 points | 17.4 points | pass |
| The port's own rule, PHerc. 0211, 30° | control minus rotation ≥ 10 points | 13.0 points | pass |
| The port's own rule, PHerc. 0211, 45° | control minus rotation ≥ 10 points | 15.5 points | pass |

By the first run's rules this pair is: P1 on 2 of 4, G1 fails, P2 on 3 of 4, G2 on 4 of 4. **Verdict: partial.**

**The port does not reproduce the effect**, by the rule set for it. The rule had two parts, and both had to hold.
- **Under tilt: met.** The rotation arm is lower in 4 of 4 tilted comparisons, by 13.0 to 18.8 points. The bar was 10 points each time.
- **At level: not met.** The rotation arm calls more ink on the blank side at level than the rule allows: 8.7 per cent against a limit of 8.4 on PHerc. 0343 and 11.4 per cent against a limit of 10.1 on PHerc. 0211 (the limit is the control's value plus 2 points).
- **What follows from the rule.** The recommendation in this write-up stands for the code that was tested at `0fb38c4`. For the port it is not shown.

A description, written after seeing these numbers, so it is not a test: at level the rotation arm's map is brighter on both sides of the sheet, not only on the blank one.
Its written side is at 28.6 per cent against the control's 20.8 (PHerc. 0343) and 42.9 per cent against the control's 28.5 (PHerc. 0211), and its written-face AUC at level is 0.59 against 0.54 and 0.80 against 0.76.
The same pattern, a brighter rotation map at level that fails the level check, also appears at the pinned commit: in 4 of the 6 earlier checkpoints (seed 42 at 2,000, seed 43 at 1,000, seed 43 at 2,000, seed 44 at 2,000) and in 0 of the 3 final ones (table under [Every saved checkpoint](#every-saved-checkpoint)).
On main the final checkpoint failed with seed 42 and held with seed 43, and over the six checkpoints saved on main the level check holds in 2 (tables below). Two pairs cannot say whether main differs from the pinned commit in this.

### Main's reader against the pinned reader

The same public checkpoint (seed 42, step 75,000), the same eight renders, the same settings, read by the two versions of villa's reader.

| Text | Angle | Written, pinned reader | Written, main's reader | Blank, pinned reader | Blank, main's reader |
|---|---|---|---|---|---|
| PHerc. 0343 | 0° | 17.8 | 17.8 | 3.3 | 3.3 |
| PHerc. 0343 | 15° | 28.3 | 28.3 | 7.7 | 7.7 |
| PHerc. 0343 | 30° | 45.4 | 45.4 | 26.8 | 26.8 |
| PHerc. 0343 | 45° | 50.3 | 50.3 | 26.2 | 26.2 |
| PHerc. 0211 | 0° | 25.3 | 25.3 | 4.3 | 4.3 |
| PHerc. 0211 | 15° | 36.8 | 36.8 | 10.8 | 10.8 |
| PHerc. 0211 | 30° | 56.5 | 56.5 | 28.5 | 28.5 |
| PHerc. 0211 | 45° | 60.8 | 60.8 | 37.3 | 37.3 |

The largest of the 16 differences is 0.0 points; the limit set beforehand was 2. So the two readers agree to within the limit, and the numbers above can be set beside the earlier runs'.
The ink maps themselves, compared pixel by pixel ([`scripts/reader_maps.py`](scripts/reader_maps.py)): 6 of the 16 are identical, and the others differ by at most 1 grey level out of 255 on at most 0.003% of their pixels.

### A second seed on main

Because the level check failed, both arms were trained on main once more, with training seed 43. What would be done with the result was written down first, in the 01:06 IST section of 24 Dec:
the rules are applied to this pair on its own, the first pair's result does not change, and "the level cost repeats" means the level check fails on at least one text again.

**PHerc. 0343**, read by main's reader

| Degrees off level | 0 | 15 | 30 | 45 |
|---|---|---|---|---|
| control, seed 42, blank side | 6% | 14% | 35% | 34% |
| control, seed 43, blank side | 7% | 14% | 36% | 34% |
| rotation, seed 42, blank side | 9% | 8% | 16% | 17% |
| rotation, seed 43, blank side | 7% | 8% | 15% | 15% |
| control, seed 42, written side | 21% | 31% | 47% | 51% |
| control, seed 43, written side | 20% | 33% | 51% | 52% |
| rotation, seed 42, written side | 29% | 31% | 38% | 44% |
| rotation, seed 43, written side | 28% | 33% | 38% | 43% |

**PHerc. 0211**, read by main's reader

| Degrees off level | 0 | 15 | 30 | 45 |
|---|---|---|---|---|
| control, seed 42, blank side | 8% | 15% | 36% | 42% |
| control, seed 43, blank side | 8% | 18% | 41% | 44% |
| rotation, seed 42, blank side | 11% | 16% | 23% | 27% |
| rotation, seed 43, blank side | 10% | 15% | 23% | 25% |
| control, seed 42, written side | 28% | 37% | 55% | 59% |
| control, seed 43, written side | 29% | 39% | 58% | 62% |
| rotation, seed 42, written side | 43% | 46% | 55% | 59% |
| rotation, seed 43, written side | 41% | 46% | 55% | 57% |

| Rule, seed 43 on main | Bar | Measured, per cent | Result |
|---|---|---|---|
| P1, PHerc. 0343, 30° | rotation blank side ≤ half of control's | 15.0 vs 17.8 | pass |
| P1, PHerc. 0343, 45° | rotation blank side ≤ half of control's | 15.4 vs 17.1 | pass |
| P1, PHerc. 0211, 30° | rotation blank side ≤ half of control's | 22.7 vs 20.7 | **fail** |
| P1, PHerc. 0211, 45° | rotation blank side ≤ half of control's | 25.2 vs 21.8 | **fail** |
| P2, PHerc. 0343, 30° | rotation blank side ≤ 2 × its level value + 2 points | 15.0 vs 16.2 | pass |
| P2, PHerc. 0343, 45° | rotation blank side ≤ 2 × its level value + 2 points | 15.4 vs 16.2 | pass |
| P2, PHerc. 0211, 30° | rotation blank side ≤ 2 × its level value + 2 points | 22.7 vs 22.4 | **fail** |
| P2, PHerc. 0211, 45° | rotation blank side ≤ 2 × its level value + 2 points | 25.2 vs 22.4 | **fail** |
| G1, PHerc. 0343 | written side ≥ 0.8 × control's; blank side ≤ control's + 2 points | written 27.9 vs 15.8; blank 7.1 vs 8.9 | pass |
| G1, PHerc. 0211 | written side ≥ 0.8 × control's; blank side ≤ control's + 2 points | written 40.9 vs 23.5; blank 10.2 vs 10.4 | pass |
| The port's own rule, PHerc. 0343, 30° | control minus rotation ≥ 10 points | 20.7 points | pass |
| The port's own rule, PHerc. 0343, 45° | control minus rotation ≥ 10 points | 18.7 points | pass |
| The port's own rule, PHerc. 0211, 30° | control minus rotation ≥ 10 points | 18.7 points | pass |
| The port's own rule, PHerc. 0211, 45° | control minus rotation ≥ 10 points | 18.4 points | pass |

**The second pair on its own:** P1 on 2 of 4, G1 holds, P2 on 2 of 4, G2 on 4 of 4. By the port's rule it **reproduces** the effect.

- **The tilt effect on main repeats.** The four gaps of this pair are 18.4 to 20.7 points; the bar was 10 each time.
- **The level cost does not repeat.** With seed 43 the level check holds on both texts (PHerc. 0343: blank 7.1 per cent against a limit of 8.9; PHerc. 0211: blank 10.2 per cent against a limit of 10.4). So on main it failed with one seed of two.
- **Over the two pairs on main.** Gaps of 10 points or more: 8 of 8. Level checks passed: 2 of 4.
- **The first pair.** Unchanged: by its rule it does not reproduce the effect.

![second pair on main](figures/tilt_mainbranch_seed43.png)

### Every saved checkpoint on main

All 6 pairs saved on main (two seeds, three steps), read on the same eight renders, blank side. Reported only: no checkpoint is chosen from this table and no test is attached to it.

| Seed | Step | PHerc. 0343 30° | PHerc. 0343 45° | PHerc. 0211 30° | PHerc. 0211 45° | Half or less | Lower |
|---|---|---|---|---|---|---|---|
| 42 | 1,000 | 25.3 vs 38.4 (+13.1) ✗ | 26.0 vs 36.1 (+10.1) ✗ | 35.5 vs 36.5 (+1.0) ✗ | 40.0 vs 43.0 (+3.0) ✗ | 0 of 4 | 4 of 4 |
| 42 | 2,000 | 20.3 vs 37.8 (+17.5) ✗ | 20.1 vs 36.9 (+16.8) ✗ | 28.4 vs 40.0 (+11.6) ✗ | 32.4 vs 46.6 (+14.2) ✗ | 0 of 4 | 4 of 4 |
| 42 | 3,000 | 16.1 vs 34.9 (+18.8) | 16.6 vs 34.0 (+17.4) | 23.2 vs 36.2 (+13.0) ✗ | 27.0 vs 42.5 (+15.5) ✗ | 2 of 4 | 4 of 4 |
| 43 | 1,000 | 15.5 vs 24.7 (+9.2) ✗ | 15.1 vs 27.0 (+11.9) ✗ | 20.8 vs 29.1 (+8.3) ✗ | 25.5 vs 33.7 (+8.2) ✗ | 0 of 4 | 4 of 4 |
| 43 | 2,000 | 11.8 vs 36.8 (+25.0) | 13.2 vs 35.1 (+21.9) | 21.6 vs 43.1 (+21.5) ✗ | 22.8 vs 45.9 (+23.1) | 3 of 4 | 4 of 4 |
| 43 | 3,000 | 15.0 vs 35.7 (+20.7) | 15.4 vs 34.1 (+18.7) | 22.7 vs 41.4 (+18.7) ✗ | 25.2 vs 43.6 (+18.4) ✗ | 2 of 4 | 4 of 4 |

Each cell: rotation arm's Bk against its control's, with the gap in points; ✗ marks a comparison that misses "half or less".
Over 6 pairs and 24 comparisons: the rotation arm is lower in 24, by 1.0 to 25.0 points; "half or less" is met in 7; the level check (G1) holds for 2 of 6 pairs.

By step, gaps of 10 points or more: 3 of 8 at 1,000, 8 of 8 at 2,000, 8 of 8 at 3,000. At 1,000 steps on main the gap is 1.0 to 13.1 points, smaller than at the pinned commit at the same step (9.2 to 30.2).

At level, for the same pairs. This table was decided after the first pair on main had been seen, so it describes and does not test:

| Seed | Step | PHerc. 0343, written, control / rotation | PHerc. 0343, blank, control / rotation | PHerc. 0343, AUC, control / rotation | PHerc. 0211, written, control / rotation | PHerc. 0211, blank, control / rotation | PHerc. 0211, AUC, control / rotation | Level check |
|---|---|---|---|---|---|---|---|---|
| 42 | 1,000 | 18.8 / 32.9 | 7.0 / 12.5 | 0.53 / 0.59 | 25.5 / 47.0 | 7.7 / 18.6 | 0.83 / 0.85 | 0 of 2 |
| 42 | 2,000 | 22.9 / 31.7 | 7.7 / 11.8 | 0.53 / 0.59 | 31.0 / 46.5 | 9.5 / 15.2 | 0.80 / 0.81 | 0 of 2 |
| 42 | 3,000 | 20.8 / 28.6 | 6.4 / 8.7 | 0.54 / 0.59 | 28.5 / 42.9 | 8.1 / 11.4 | 0.76 / 0.80 | 0 of 2 |
| 43 | 1,000 | 13.1 / 28.1 | 3.5 / 7.5 | 0.53 / 0.59 | 19.7 / 45.5 | 3.2 / 11.1 | 0.78 / 0.84 | 0 of 2 |
| 43 | 2,000 | 20.5 / 24.5 | 6.7 / 5.3 | 0.56 / 0.57 | 30.3 / 39.0 | 9.1 / 8.7 | 0.82 / 0.75 | 2 of 2 |
| 43 | 3,000 | 19.8 / 27.9 | 6.9 / 7.1 | 0.55 / 0.59 | 29.4 / 40.9 | 8.4 / 10.2 | 0.79 / 0.78 | 2 of 2 |

These pairs are not a third or fourth seed of the runs above. Main's trainer, patch sampler and augmentation library all differ from the pinned commit's, so they are reported here on their own and not added to the counts above.
Two pairs, two seeds. The labelled test on the other three scrolls was not run on main.

Checkpoints at step 3,000 (not uploaded): `ctl` sha256 `7a7a286ea25f9f215af4c2092b0422d97e0655d8cfac46818c754279004796de`; `rot` sha256 `eef8023e308c9f850255a5d41e19a6ac1596484a49c28479a200fed807429eb3`; `ctlb` sha256 `d421e9d78abe275b7cc03765673652527547bc844f59b289ef0ca0044eacd434`; `rotb` sha256 `99b6ba12502e0a56f6e4d810a226da7085dbf8884b7ec3c2e44a6404ba8f4e81`.

## Against what already exists

**Reading upright** is the existing remedy (PR #2664). On this series that is the stock model on the level render. The rotation
fine-tune, read at whatever angle the patch came out, against it:

| PHerc. 0343 | written side | blank side |
|---|---|---|
| stock, read upright (0°) | 18% | 3% |
| rotation fine-tune at 0° | 26% | 6% |
| rotation fine-tune at 15° | 30% | 6% |
| rotation fine-tune at 30° | 34% | 12% |
| rotation fine-tune at 45° | 39% | 14% |

| PHerc. 0211 | written side | blank side |
|---|---|---|
| stock, read upright (0°) | 25% | 4% |
| rotation fine-tune at 0° | 38% | 9% |
| rotation fine-tune at 15° | 42% | 13% |
| rotation fine-tune at 30° | 50% | 18% |
| rotation fine-tune at 45° | 54% | 23% |

Reading upright keeps the blank side cleaner. It also needs the patch's angle to be known first. The two remedies do not
compete: a model trained with turns can still be read upright.

**Reader V4** ([`domenicor046/reader-v4`](https://huggingface.co/domenicor046/reader-v4)) is a recent public ink model. It was trained with a different loss on thin
centreline labels, so it draws pen-width strokes and covers less of each letter's area on both sides of the sheet. Its published weights, read on the same eight renders:

| PHerc. 0343 | 0° | 15° | 30° | 45° |
|---|---|---|---|---|
| Reader V4, written side | 27% | 30% | 40% | 45% |
| Reader V4, blank side | 2% | 4% | 12% | 16% |
| rotation fine-tune, blank side | 6% | 6% | 12% | 14% |
| stock `ink_9um`, blank side | 3% | 8% | 27% | 26% |

| PHerc. 0211 | 0° | 15° | 30° | 45° |
|---|---|---|---|---|
| Reader V4, written side | 28% | 33% | 44% | 50% |
| Reader V4, blank side | 3% | 3% | 6% | 8% |
| rotation fine-tune, blank side | 9% | 13% | 18% | 23% |
| stock `ink_9um`, blank side | 4% | 11% | 28% | 37% |

- **On PHerc. 0211, Reader V4 is the cleanest model here at every angle.** It calls 3% level and 8% at 45 degrees, against 9% and 23% for the rotation fine-tune.
  On PHerc. 0343 it is cleaner at 0 and 15 degrees and about level with the rotation fine-tune at 30 and 45 (12.4 and 15.7 per cent against 12.3 and 14.1).
- **Tilt still raises its false ink.** From level to 45 degrees its blank-side ink grows 2.4 times on PHerc. 0211 and 7.5 times on PHerc. 0343 (2% to 16%). The config stored in its checkpoint
  names the `default` augmentation preset, the same name as the stock model's. I have not read its training code, so I do not know which turns it trained with.
- **PHerc. 0343 may not be a held-out text for Reader V4.** Its stored training list has six segments of a scroll it names `0343P`, and its model card shows the PHerc. 0343 line without calling it never-seen,
  as it does for its other two examples. PHerc. 0211 is not in that list.
- **How it was read.** By the pinned commit's reader, not the author's `koine_machines` command. Its config names a training loss the pinned commit does not know, so that one entry, unused when reading,
  was replaced by the stock one. No weight changed (checksum over all weights before and after in [`results/adopt_rv4.log`](results/adopt_rv4.log)).

So the any-angle turn is tested here on `ink_9um` only. Whether it would lower Reader V4's remaining tilt effect is not tested.

## Three more scrolls, with hand labels

Five public hand-labelled surfaces on PHerc. 0841, PHerc. 0009B and PHerc. 0500P2 (label set `20260918`). None is in the
fine-tune, and none of these scrolls is in the training list stored in the stock checkpoint (PHerc. 0139, 0814, 1667 and Paris 4).
Here the image stack is turned in its own plane, the model reads it, and the ink map is turned back and scored against the hand labels. That is a different operation from turning
the mesh, and it resamples the image once, so read these numbers as a second kind of evidence, not as a repeat of the first.

AUC of the ink map against the hand labels, written side, fine-tune seed 42:

| Surface | Model | 0° | 15° | 30° | 45° |
|---|---|---|---|---|---|
| PHerc. 0841 `s0841w00` | stock | 0.75 | 0.79 | 0.66 | 0.62 |
| PHerc. 0841 `s0841w00` | control | 0.67 | 0.71 | 0.58 | 0.50 |
| PHerc. 0841 `s0841w00` | rotation | 0.70 | 0.70 | 0.65 | 0.60 |
| PHerc. 0841 `s0841g1` | stock | 0.72 | 0.73 | 0.65 | 0.66 |
| PHerc. 0841 `s0841g1` | control | 0.66 | 0.65 | 0.59 | 0.59 |
| PHerc. 0841 `s0841g1` | rotation | 0.66 | 0.64 | 0.64 | 0.67 |
| PHerc. 0841 `s0841g2` | stock | 0.75 | 0.72 | 0.66 | 0.66 |
| PHerc. 0841 `s0841g2` | control | 0.68 | 0.65 | 0.61 | 0.56 |
| PHerc. 0841 `s0841g2` | rotation | 0.72 | 0.66 | 0.65 | 0.65 |
| PHerc. 0009B `s0009B` | stock | 0.80 | 0.79 | 0.71 | 0.69 |
| PHerc. 0009B `s0009B` | control | 0.77 | 0.74 | 0.70 | 0.68 |
| PHerc. 0009B `s0009B` | rotation | 0.79 | 0.77 | 0.77 | 0.74 |
| PHerc. 0500P2 `s0500P2` | stock | 0.73 | 0.66 | 0.64 | 0.65 |
| PHerc. 0500P2 `s0500P2` | control | 0.69 | 0.61 | 0.60 | 0.60 |
| PHerc. 0500P2 `s0500P2` | rotation | 0.70 | 0.67 | 0.66 | 0.67 |

Share of hand-labelled blank the model calls ink:

| Surface | Model | 0° | 15° | 30° | 45° |
|---|---|---|---|---|---|
| `s0841w00` | stock | 8% | 7% | 25% | 45% |
| `s0841w00` | control | 14% | 14% | 34% | 57% |
| `s0841w00` | rotation | 15% | 17% | 26% | 34% |
| `s0841g1` | stock | 13% | 9% | 32% | 49% |
| `s0841g1` | control | 16% | 15% | 37% | 56% |
| `s0841g1` | rotation | 17% | 16% | 28% | 31% |
| `s0841g2` | stock | 6% | 8% | 23% | 42% |
| `s0841g2` | control | 13% | 18% | 40% | 58% |
| `s0841g2` | rotation | 12% | 16% | 26% | 35% |
| `s0009B` | stock | 5% | 5% | 22% | 38% |
| `s0009B` | control | 7% | 9% | 28% | 42% |
| `s0009B` | rotation | 5% | 6% | 10% | 15% |
| `s0500P2` | stock | 11% | 26% | 38% | 26% |
| `s0500P2` | control | 15% | 33% | 42% | 31% |
| `s0500P2` | rotation | 6% | 13% | 14% | 10% |

![five labelled surfaces](figures/turn_seed42.png)

- Against the **control**, the rotation arm has the higher AUC on 10 of 10 tilted comparisons (by 0.04 to 0.10) and calls less blank ink on 10 of 10.
- Against the **stock model**, it has the higher AUC on 5 of 10 tilted comparisons and on 0 of 5 at level. It calls less blank ink on 8 of 10 tilted.
- AUC falls as the stack is turned for every model, the rotation arm included.
- At level both fine-tunes are behind the stock model. Three thousand steps on PHerc. 0139 alone pulled them towards that scroll.

![the same window on each surface, level and at 45 degrees](figures/turn_seed42_a45.png)

One window per surface, chosen by a rule before any model was read: the 1024 × 1536 window holding the most labelled ink.
The same window in every column. Whether a map shows the labelled letters is for a person to judge.

### Second seed, and two checks of the measurement

The labelled test was run again with the seed-43 fine-tunes. The rule, written before the run: it repeats if the rotation arm's
AUC is above the control's on at least 8 of the 10 tilted comparisons.

- Rotation above control on **10 of 10** (by 0.05 to 0.09): **it repeats**.
- Rotation above the stock model on 5 of 10 tilted and 0 of 5 at level.
- **Quarter-turn check.** An exact 90 degree turn resamples nothing, and the stock model was trained with quarter turns, so its AUC should not move. It stays within 0.03 on 4 of 5 surfaces: pass.
- **There-and-back check.** The stack turned 45 degrees and turned back is level again but resampled twice. The stock model loses more than 0.03 AUC on no surface, so resampling alone does not explain the fall with angle.
- **What the quarter turn still changes.** AUC holds, but the map is not the same map: its correlation with the model's own level map at 90 degrees is 0.41 to 0.53 for the stock model, 0.32 to 0.43 for the control and 0.53 to 0.59 for the rotation arm. There and back it is about 0.97 for the stock model, so the turning code is not the reason. I have no explanation for this yet, and it is reported, not used in any rule.
- **Repeat check.** The stock model's 20 rows against the first run: largest AUC difference 0.0000.

| Surface | Model | 0° | 15° | 30° | 45° |
|---|---|---|---|---|---|
| `s0841w00` | stock | 0.75 | 0.79 | 0.66 | 0.62 |
| `s0841w00` | control, seed 43 | 0.66 | 0.69 | 0.59 | 0.54 |
| `s0841w00` | rotation, seed 43 | 0.70 | 0.71 | 0.65 | 0.60 |
| `s0841g1` | stock | 0.72 | 0.73 | 0.65 | 0.66 |
| `s0841g1` | control, seed 43 | 0.64 | 0.65 | 0.59 | 0.60 |
| `s0841g1` | rotation, seed 43 | 0.65 | 0.65 | 0.64 | 0.67 |
| `s0841g2` | stock | 0.75 | 0.72 | 0.66 | 0.66 |
| `s0841g2` | control, seed 43 | 0.67 | 0.66 | 0.61 | 0.59 |
| `s0841g2` | rotation, seed 43 | 0.71 | 0.68 | 0.65 | 0.66 |
| `s0009B` | stock | 0.80 | 0.79 | 0.71 | 0.69 |
| `s0009B` | control, seed 43 | 0.78 | 0.75 | 0.68 | 0.66 |
| `s0009B` | rotation, seed 43 | 0.78 | 0.77 | 0.77 | 0.75 |
| `s0500P2` | stock | 0.73 | 0.66 | 0.64 | 0.65 |
| `s0500P2` | control, seed 43 | 0.67 | 0.61 | 0.59 | 0.62 |
| `s0500P2` | rotation, seed 43 | 0.71 | 0.67 | 0.66 | 0.68 |

![five labelled surfaces, seed 43](figures/turn_seed43.png)

### Third seed

The labelled test a third time, with the seed-44 fine-tunes. Same rule, written before the run (20:09 IST section): it repeats if the rotation arm's AUC is above the control's on at least 8 of the 10 tilted comparisons.

- Rotation above control on **10 of 10** (by 0.04 to 0.10): **it repeats**.
- Rotation above the stock model on 5 of 10 tilted and 0 of 5 at level.
- **Repeat check.** The stock model's 20 rows against the first run: largest AUC difference 0.0000.

| Surface | Model | 0° | 15° | 30° | 45° |
|---|---|---|---|---|---|
| `s0841w00` | stock | 0.75 | 0.79 | 0.66 | 0.62 |
| `s0841w00` | control, seed 44 | 0.66 | 0.73 | 0.57 | 0.52 |
| `s0841w00` | rotation, seed 44 | 0.71 | 0.71 | 0.64 | 0.60 |
| `s0841g1` | stock | 0.72 | 0.73 | 0.65 | 0.66 |
| `s0841g1` | control, seed 44 | 0.64 | 0.67 | 0.60 | 0.59 |
| `s0841g1` | rotation, seed 44 | 0.65 | 0.64 | 0.63 | 0.65 |
| `s0841g2` | stock | 0.75 | 0.72 | 0.66 | 0.66 |
| `s0841g2` | control, seed 44 | 0.69 | 0.65 | 0.61 | 0.56 |
| `s0841g2` | rotation, seed 44 | 0.72 | 0.67 | 0.66 | 0.65 |
| `s0009B` | stock | 0.80 | 0.79 | 0.71 | 0.69 |
| `s0009B` | control, seed 44 | 0.77 | 0.75 | 0.68 | 0.66 |
| `s0009B` | rotation, seed 44 | 0.79 | 0.78 | 0.78 | 0.75 |
| `s0500P2` | stock | 0.73 | 0.66 | 0.64 | 0.65 |
| `s0500P2` | control, seed 44 | 0.68 | 0.60 | 0.59 | 0.60 |
| `s0500P2` | rotation, seed 44 | 0.70 | 0.66 | 0.66 | 0.68 |

![five labelled surfaces, seed 44](figures/turn_seed44.png)

## A side probe: one block read without a mesh

A reader that works on a block of the scan, with no mesh, cannot know which way the text runs on the sheet. So it meets tilted text all the time, which is where a tilt-tolerant model should matter.
I tried that on one block of PHerc. 0343, 256 voxels a side, holding part of letter 5. The block is cut into stacks of planes along the sheet's normal, each stack is read by the ordinary reader,
the result is written back into the block, and it is compared on the held-out mesh with the ordinary read of the same pixels. The sheet normal is taken from the mesh in both frames below, so this tests the readers. It is not a method.

- **Frame A:** text rows level.
- **Frame B:** "up" is the scroll's long axis projected onto the sheet, which is all a method without a mesh could know. It leaves the text 12 to 21 degrees off level (median 17).

| Frame | Model | r with the ordinary read | called ink, written layer order | called ink, blank layer order |
|---|---|---|---|---|
| frame A | stock | +0.60 | 35% | 2% |
| frame A | control | +0.56 | 51% | 18% |
| frame A | rotation | +0.41 | 46% | 14% |
| frame B | stock | +0.38 | 62% | 19% |
| frame B | control | +0.16 | 83% | 50% |
| frame B | rotation | +0.42 | 64% | 31% |
| frame C (normals from the block alone) | stock | +0.17 | 47% | 19% |

- **By the rule written before either fine-tune read the block: no help shown.** The bar was half the control's blank-order ink in frame B. The rotation arm calls 31% and the control 50%.
- The rotation arm does beat its control in frame B (r +0.42 against +0.16). The stock model has the least blank-order ink in both frames.
- Losing the text direction costs the stock model too: r falls from +0.60 to +0.38 and blank-order ink rises from 2% to 19%.
- Both fine-tunes call far more blank-order ink than the stock model even with the text level (14% and 18% against 2%). On these plane stacks the short fine-tune cost more than it did on rendered surfaces.
- Frame C takes the sheet normal from a local structure tensor of the block, with no mesh, and reads on a fixed grid of positions. Its two settings were picked on this same block against the mesh (median error 4.4 degrees at eleven points).
  Even so it agrees with the ordinary read at only r +0.17, against +0.38 for frame B. So a simple estimate of the sheet's direction and position is not enough here. A mesh-free reader of this kind needs a real surface estimate first.
- The ordinary read used for r is the stock model's, so the stock rows have a head start on r. The blank-order column does not depend on it.
- One block and one letter. An example, not a rate. The rule and what had been seen when it was written are in the 08:34 IST section of [`prereg/PREREG.md`](prereg/PREREG.md).

## What this does not show

- **A full training run.** These are 3,000-step fine-tunes of a 75,000-step model, on one scroll. Whether training from scratch with any-angle turns removes the rest of the failure is not tested here.
- **A better reader.** At level, on scrolls outside the fine-tune, the stock model is ahead of both fine-tunes. Do not swap these checkpoints in for `ink_9um`.
- **Angles beyond the two texts and five surfaces above.** Two known texts, mesh-turned; five labelled surfaces, image-turned.
- **That the port works as the original does.** By its own rule it did with one seed of two: the fall under tilt is there both times, and the level check failed once. The port was trained twice, with two seeds, and read on the two known texts only.
- **Letters.** Every number here is a share of pixels or an AUC. None of it says a person can read more text. The pictures are there for people to judge.
- **The `validation.zarr` arrays** that ship with the hand labels are not used; their meaning is not documented, so scoring uses the supervision mask only.
- **A fixed size of effect.** How far the false ink falls depends on the seed and on when the fine-tune is stopped. Over the nine pairs of checkpoints read here, the "half or less" bar is met in 18 of 36 comparisons. Three seeds are a small sample; I give no error bars.

## Doing it again

```bash
git clone https://github.com/ScrollPrize/villa && cd villa && git checkout 0fb38c45b488e192566ea83ae36369cb6db92652
git apply /path/to/augmentation.patch
cd vesuvius && uv sync --frozen --extra models
# control:   FL_ANY_ANGLE unset      rotation:   FL_ANY_ANGLE=0.7
FL_ANY_ANGLE=0.7 uv run python -m vesuvius.ink_detection.training.train results/train_rot.json
```

[`results/train_ctl.json`](results/train_ctl.json) and [`results/train_rot.json`](results/train_rot.json) are the two training configs as run (paths are the Kaggle ones).
The tilt renders are made as in [levelling](../levelling/README.md); the two scorers are `levelling/known_row_eval.py` and `levelling/reference_map_eval.py`.
[`scripts/judge.py`](scripts/judge.py) applies the frozen rules to their logs and prints the verdict above:

```bash
python3 scripts/judge.py results/scores_main
python3 scripts/judge_turn.py results/turn_seed42.csv
```

The `scripts/*_template.py` files are the Kaggle kernels exactly as they ran. They fetch my renders through private links, so they are a record of what ran more than a one-command rerun.

## Files

| File | What it is |
|---|---|
| `augmentation.patch` | the change, against villa `0fb38c45` |
| `prereg/` | the frozen rules, the dated additions, and a checksum and time for each state of the file |
| `results/scores_main/` | the two scorers' logs for the first run, as written by the kernel |
| `results/verdict_*.md` | `judge.py` output: tables, each rule with its numbers, the verdict |
| `results/turn_*.csv` | the labelled test, one row per surface, model, side and angle |
| `figures/` | the charts and the side-by-side pictures |
| `scripts/` | everything that produced the above |
| `port/` | the same change for villa's current main, as a new preset, with its test job and the result |

Checkpoints (138 MB each, not in this folder):

| File | sha256 |
|---|---|
| `ctl_ckpt_003000.pth` | `75ec0fc2070775d23a47e25a973fa990bafa79f5df411b31d8769b8acf2f35f6` |
| `rot_ckpt_003000.pth` | `75ebd4cc6208237e391bb821beca5438b8fdb07de4db6633bfae1c4e12e3431a` |
| `ctlb_ckpt_003000.pth (seed 43)` | `edf0b7674e5b8af92ba2cc21fbd7fa4237e3ebdb06aa459007b8cf129a42290b` |
| `rotb_ckpt_003000.pth (seed 43)` | `14fead22f29719c16c3bfe4e74c3c7c888c6fc834318f2dbfdb21d62c3e0d666` |
| `ctlc_ckpt_003000.pth (seed 44)` | `5b444574219cd1fb7bf1d7d1817f3bc91154d11d471beb0a2ed2be4255ec05ec` |
| `rotc_ckpt_003000.pth (seed 44)` | `b16ecd14e40197a699e5dd88158fe27b38e95bc9899bad72deb1370af0c525d8` |

