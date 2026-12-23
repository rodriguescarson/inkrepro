# Any-angle turns in training, tested against the tilt failure of the 9 µm ink models

On a patch whose text rows sit 15 to 45 degrees off the image axes, the 9 µm ink models call ink where there is none
([levelling](../levelling/README.md), November 2026). Uri Kartoun named the likely cause in
[villa PR #2664](https://github.com/ScrollPrize/villa/pull/2664): training turns patches by quarter turns only. His remedy
works on the reading side: turn the render upright, read it, turn the result back.

This folder tests the other remedy, on the training side. Two fine-tunes of the public `ink_9um` model that differ in one
thing: one of them also turns each training patch by a random angle. Everything else is the same, including the seed.

Measured on 22 and 23 December 2026. The pass and fail rules were written down, with a checksum, before training.

## The short answer

- **It lowers the false ink under tilt in every comparison, with both seeds.** On two texts with a known answer, tilted 30 and 45 degrees, the rotation-trained model calls ink on 12% to 24% of the
  letter area on the blank side of the sheet, where there is nothing to find. The control fine-tune calls 34% to 44%.
  That is 15 to 25 points lower in all 8 comparisons; the rotation arm's false ink is 33% to 63% of its control's.
- **By my own rules the first run is a partial pass.** The bar was "half the control's false ink or less". 3 of 4 comparisons clear it; the miss is PHerc. 0211 at 45 degrees, 23.2 per cent against a bar of 21.8.
- **A second seed does not repeat the pass.** With fine-tune seed 43, 2 of 4 comparisons clear the bar and nothing is lost at level. The rule for "it repeats" was 3 of 4, so by that rule it does not. Over the two seeds, 5 of 8 comparisons reach "half or less": the fall is there every time, the size of it is not always what I asked for.
- **It is not a full fix.** The rotation-trained model's false ink still rises with tilt (6% level to 14% at 45 degrees on PHerc. 0343, 9% to 23% on PHerc. 0211).
  Reading upright with the stock model is still cleaner on the blank face.
- **On hand labels from three other scrolls, it beats the control under tilt on 10 of 10 comparisons, and the stock model on 5 of 10.**
  A 3,000-step fine-tune on one scroll costs accuracy on other scrolls, and at level the stock model is ahead on 5 of 5 surfaces.
- **Reader V4 is already cleaner than either fine-tune.** On PHerc. 0211, which is not in its training list, it calls 3% of the letter area on the blank side level and 8% at 45 degrees. Its false ink still grows with tilt, from a lower start.
- **So this is a recommendation, not a new reader.** Put any-angle turns in the augmentation of the next full training run.
  The checkpoints here are evidence for that. They are not meant to replace `ink_9um`.

## The change

One transform ahead of the existing mirrors and quarter turns: with probability 0.7, turn the 3D patch in its own plane by
a uniform angle between -45 and +45 degrees. The quarter turns that follow make that every angle. The label and the
supervision mask turn with the image. What falls outside the source patch is zero in the image and unsupervised in the mask.

It is 17 added lines in `vesuvius/src/vesuvius/ink_detection/data/augmentations.py`, switched on by an environment variable
so that the control arm runs the same file: [`augmentation.patch`](augmentation.patch), against villa commit `0fb38c4`.

Before training, a test checked that the label stays on the image after the transform (overlap 0.997 or more on 60 draws; 0.996 or more when the same test ran again before the second-seed run),
and that with the switch off no patch is turned: [`results/regtest_on.json`](results/regtest_on.json), [`results/regtest_off.json`](results/regtest_off.json).

Villa's main branch has since moved ink training onto `vc_reader.transforms`, which already has an `Affine` transform with a
`degrees` argument. I have not ported or tested the option there.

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

### Earlier in the fine-tune

The seed-42 checkpoints at 1,000 and 2,000 steps, on the same renders. Reported only; no rule was set for these.

| PHerc. 0343, blank side | 30° | 45° |
|---|---|---|
| control, step 1,000 | 40% | 39% |
| control, step 2,000 | 38% | 38% |
| control, step 3,000 | 37% | 36% |
| rotation, step 1,000 | 14% | 16% |
| rotation, step 2,000 | 17% | 20% |
| rotation, step 3,000 | 12% | 14% |

| PHerc. 0211, blank side | 30° | 45° |
|---|---|---|
| control, step 1,000 | 45% | 50% |
| control, step 2,000 | 40% | 44% |
| control, step 3,000 | 39% | 44% |
| rotation, step 1,000 | 16% | 20% |
| rotation, step 2,000 | 24% | 31% |
| rotation, step 3,000 | 18% | 23% |

Held against the same "half or less" bar, the three checkpoints of the first run give 4, 1 and 3 of 4. So where a run lands against that bar depends on when it is stopped:
from one checkpoint to the next the rotation arm moves by up to 11 points and the control by up to 7. The gap between the arms is larger than that at every checkpoint
(13 to 30 points over all 16 comparisons made here).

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
- **Villa's main branch.** The patch is against commit `0fb38c45`. Main now builds augmentation from `vc_reader.transforms`; the option is not ported.
- **Letters.** Every number here is a share of pixels or an AUC. None of it says a person can read more text. The pictures are there for people to judge.
- **The `validation.zarr` arrays** that ship with the hand labels are not used; their meaning is not documented, so scoring uses the supervision mask only.
- **A fixed size of effect.** How far the false ink falls depends on the seed and on when the fine-tune is stopped. Over the four pairs of checkpoints read here, the "half or less" bar is met on 4, 1, 3 and 2 of 4. Two seeds are a small sample; I give no error bars.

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

Checkpoints (138 MB each, not in this folder):

| File | sha256 |
|---|---|
| `ctl_ckpt_003000.pth` | `75ec0fc2070775d23a47e25a973fa990bafa79f5df411b31d8769b8acf2f35f6` |
| `rot_ckpt_003000.pth` | `75ebd4cc6208237e391bb821beca5438b8fdb07de4db6633bfae1c4e12e3431a` |
| `ctlb_ckpt_003000.pth (seed 43)` | `edf0b7674e5b8af92ba2cc21fbd7fa4237e3ebdb06aa459007b8cf129a42290b` |
| `rotb_ckpt_003000.pth (seed 43)` | `14fead22f29719c16c3bfe4e74c3c7c888c6fc834318f2dbfdb21d62c3e0d666` |

