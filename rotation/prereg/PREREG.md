# Pre-registration: does any-angle rotation in training remove the tilt failure of the 9 µm ink models?

Written 23 Dec 2026, before any run of this experiment has produced an ink map. The file's SHA-256 is recorded in
`PREREG.md.sha256` at the same time. Later changes go in a dated section at the bottom, never in the text above it.

## Background

November 2026 (inkrepro `levelling/`): three public ink models call ink on the blank face of a sheet, and lose their
crisp strokes, when the text rows on the render are 15 to 45 degrees off the image axes. Quarter turns cost little.

Read on 23 Dec 2026 in the trainer both model families use
(`villa/vesuvius/src/vesuvius/ink_detection/data/augmentations.py`, at commit `0fb38c45` and on `main`): the only
geometric augmentations are mirrors, quarter turns and transposes. No patch is ever turned by another angle.

## Hypothesis

The tilt failure comes from that gap in the augmentation. Adding an in-plane turn by a uniform random angle will
remove most of it without hurting level reading.

## Design

| Item | Choice |
|---|---|
| Start checkpoint | `scrollprize/ink_9um`, `hybrid_3d2d-seed42/step-075000.pth` (public) |
| Training labels | public `ink_9um` labels, the five native 9.362 µm PHerc. 0139 segments (w035, w039, w040, w041, w044) |
| Training volumes | their published surface volumes in the open-data bucket, unchanged |
| Arm `ctl` | fine-tune with the trainer's stock augmentation |
| Arm `rot` | the same, plus one transform ahead of the quarter turns: with probability 0.7, turn the patch in its plane by a uniform angle in [-45°, +45°] (bilinear for the image, nearest for labels and masks; outside the source patch is unsupervised) |
| Everything else | identical in both arms: steps, batch, learning rate (0.2 × the original), seed 42, data, code commit |
| `base` | the start checkpoint, not trained further, read in the same run |
| Test texts | PHerc. 0343 (18 published letter boxes) and PHerc. 0211 (published three-row surface and probability map). Neither scroll is in the training data of the start checkpoint or of this fine-tune |
| Test renders | the November tilt series: the mesh itself turned 0°, 15°, 30°, 45° and rendered with `vc_render_tifxyz`; no image is rotated |
| Reading | `vesuvius.ink_detection.inference.infer`, overlap 0.5, hann blend, 17 layers centred on the mesh, both directions (both faces) |
| Scoring | the two published scripts, unchanged: `known_row_eval.py` (PHerc. 0343) and `reference_map_eval.py` (PHerc. 0211) |

## Measures

For each model (base, ctl, rot), text and angle:

- **W** = share of pixels at 128 or more inside the known ink, on the written face.
- **Bk** = the same share at the same places on the blank face (the other reading direction).

November values for `base` (PHerc. 0343): Bk = 3%, 8%, 27%, 26% at 0°, 15°, 30°, 45°. PHerc. 0211: 4%, 11%, 29%, 37%.

## Pass and fail, decided now

The comparison that counts is `rot` against `ctl` at the final step. Intermediate checkpoints are reported, not chosen from.

| Test | Passes when |
|---|---|
| P1 false ink when tilted | `rot` Bk is at most half of `ctl` Bk at 30° and at 45°, on both texts (4 comparisons, all must hold) |
| P2 tilt no longer matters | `rot` Bk at 30° and 45° is at most 2 × its own level Bk + 2 points, on both texts |
| G1 no harm when level | `rot` W(0°) is at least 0.8 × `ctl` W(0°), and `rot` Bk(0°) is at most `ctl` Bk(0°) + 2 points, on both texts |
| G2 the written face is still read | `rot` (W − Bk) at 30° and 45° is at least 0.8 × its own level (W − Bk), on both texts |

- **Success** = P1 and G1 hold. P2 and G2 are reported either way.
- **Partial** = P1 holds on one text only, or for one of the two angles. Reported as partial.
- **Failure** = P1 does not hold on either text. Then the guess "trained on level text only" is wrong or incomplete,
  and that is what gets written up.
- If `ctl` itself no longer shows the failure (Bk at 30° under 2 × its level value), the fine-tune data, not the
  rotation, explains the change, and no claim is made for the rotation.

## Also reported, not pass/fail

- The same table for share at 170 and 200 or more, and for the background band around the letters.
- How well each tilted map agrees with the same model's level map once both are carried to the same 3D points.
- The same seven letters at each angle for the three models, as pictures. Whether a mark is a letter is for a person to judge.
- A second seed of the start checkpoint (`seed43`) as a measure of how much these numbers move between two trainings
  that differ only by seed. A difference between arms smaller than that is not claimed.

## Limits known in advance

- One model family, one start checkpoint, five training segments from one scroll.
- Two test texts, both with ink strong enough to have been read already.
- The fine-tune sees far less data than the original training, so both arms may drift from the start checkpoint. The
  `ctl` arm exists to measure that drift.

## Added 23 Dec 2026, 00:30 IST (still before any ink map from this experiment)

Nothing above is changed. Found after freezing, by searching the villa tracker:

- villa PR #2664 (Uri Kartoun, opened 23 Nov, closed unmerged by the 28-day timer on 22 Dec) already names the same
  cause ("Training augments with flips and 90-degree turns only") and offers the other remedy: turn the render upright
  before reading, then turn the prediction back. A comment there (Kevin Hirsch, 26 Nov) measures reader-v3 and Rectina m4
  losing a bit over a third of their line contrast near 45 degrees on PHerc. 0846B.
- So the existing method to compare against is "read upright". On the mesh-turned test series that is the 0 degree
  render read by `base`.

Extra comparisons, reported and not pass/fail:

| Comparison | What it answers |
|---|---|
| `rot` at 15, 30, 45 degrees against `base` at 0 degrees (W, Bk, W − Bk) | does the retrained model, read without any upright step, match the stock model read upright? |
| The same three models on public surface volumes of further scrolls, with the image stack turned in its plane by 0, 15, 30, 45 degrees and the prediction turned back | the prize page asks for before/after on several scrolls; this series turns the image, not the mesh, and is labelled so |
| Where hand labels exist for a test surface, ink overlap with the labels at each angle | a measure that does not depend on any model's own level reading |

## Added 23 Dec 2026, 05:44 IST (after the first result; before the second-seed run exists)

Nothing above is changed. The first result, by the rules above, at step 3,000 (`results/rot/verdict_main.md`):

| Test | PHerc. 0343 30° | PHerc. 0343 45° | PHerc. 0211 30° | PHerc. 0211 45° |
|---|---|---|---|---|
| P1 `rot` Bk at most half of `ctl` Bk | 12.3 vs 37.0, pass | 14.1 vs 36.0, pass | 18.5 vs 39.4, pass | 23.2 vs 43.6, **fail** (half is 21.8) |
| P2 at most 2 × own level Bk + 2 | pass | **fail** (14.1 vs 13.8) | pass | **fail** (23.2 vs 20.0) |
| G2 | pass | pass | pass | pass |

G1 passes on both texts. `ctl` still shows the failure on both texts. **Verdict: Partial.** That verdict stands whatever
the runs below show.

Two follow-ups, decided now, before either exists:

1. **Second fine-tune seed.** Both arms are trained again with training seed 43 in place of 42 (`ctlb`, `rotb`); same
   start checkpoint, data, steps, batch and learning rate. They are read on the same eight renders at step 3,000 and
   scored with the same scorers.
   - "Replicates" = with seed 43, P1 holds on at least 3 of the 4 comparisons and G1 holds on both texts.
   - Each seed is reported on its own. The two-seed mean of Bk per arm is also reported, labelled as a mean of two.
   - The spread between the two seeds of the same arm (|`ctl` − `ctlb`|, |`rot` − `rotb`|) is reported next to the spread
     between the two published start checkpoints. A `rot` against `ctl` gap is claimed only where it is larger than the
     largest of these spreads.
2. **Earlier checkpoints of the first run.** The saved 1,000- and 2,000-step checkpoints of `ctl` and `rot` are read on
   the same renders. Reported as a table of Bk and W against steps. No checkpoint is chosen from it and no test is
   attached to it; it only shows whether the numbers were still moving at 3,000 steps.

Not decided here and not claimed: whether a full-length training run with the rotation removes the rest of the effect.

## Added 23 Dec 2026, 05:48 IST (before the reader-v4 reads exist)

Nothing above is changed. One more existing method is read on the same eight renders, as published and with the same
inference command: **Reader V4** (Domenico Russo, `domenicor046/reader-v4`, sha256 `d3bf96b9…fab8fecb` on its model card),
the newest public ink model (November 2026). Reader V3 was read on this series in November.

Reported, not pass/fail: its W, Bk, band and 200+ shares at each angle, next to the four models above. No claim is made
about Reader V4 beyond those numbers; it was trained by another method on other labels and is not an arm of this experiment.

## Added 23 Dec 2026, 07:20 IST (after the first labelled test, seed 42; before the second labelled test exists)

Nothing above is changed. The first labelled test (five hand-labelled surfaces on PHerc. 0841, 0009B and 0500P2; image
stack turned in its plane, ink map turned back, scored against the hand labels) has been read. What it showed, so that
the rules below are not mistaken for predictions made blind:

- Written-face AUC, rotation arm against control arm, at 30° and 45°: higher on 10 of 10 comparisons.
- The same against the stock model: higher on 5 of 10 (both angles on PHerc. 0009B and 0500P2, one of six on PHerc. 0841).
- At level the stock model has the highest AUC on 5 of 5 surfaces: the short fine-tune on PHerc. 0139 costs accuracy
  on other scrolls, in both arms.
- AUC falls with the turn for every model, the rotation arm included.

A second labelled test is run with the seed-43 fine-tunes (`ctlb`, `rotb`, step 3,000) and the stock model. Same five
surfaces, same windows rule, same scoring code. Angles 0°, 15°, 30°, 45° and two checks of the evaluator itself:

| Check | What it is | Rule, decided now |
|---|---|---|
| Quarter turn (90°) | the stack turned by an exact quarter turn, no resampling; the stock training already has quarter turns | Passes if the stock model's written-face AUC at 90° is within 0.03 of its AUC at level on at least 4 of 5 surfaces. If it fails, the labelled test cannot separate the angle from the turn-and-turn-back chain, and it is reported as an unvalidated measure. |
| There and back (coded 360) | the stack turned 45° and turned back, so level again but resampled twice | Reported per model: AUC here minus AUC at level. Where the stock model loses more than 0.03, resampling alone explains part of the fall seen at 15° to 45° on that surface, and the write-up says so. |
| Repeat | the stock model's rows at 0° to 45°, against the same rows of the first run | Same inputs and code, so they should agree. The largest AUC difference is reported. |

Rule for the second seed: **the labelled test replicates** if `rotb`'s written-face AUC is above `ctlb`'s on at least 8 of
the 10 comparisons (5 surfaces × 30°, 45°). Also reported, with no rule: `rotb` against the stock model on the same 10,
the level rows, and the share of hand-labelled blank called ink. Each seed is reported on its own.

## Added 23 Dec 2026, 07:23 IST (Reader V4: first attempt read nothing; before any Reader V4 map exists)

The Reader V4 file matched its published checksum and loaded as plain weights, but the pinned villa commit's reader
refused it before reading a single patch: the checkpoint's config names its training loss (`BrierNNPULoss`), which
this commit does not know. The loss is not used when reading. For the second attempt the loss entry in the config
is replaced by the stock checkpoint's; no weight is changed (a checksum over all weights is printed before and after),
and any other mismatch stops the read instead of being patched. So Reader V4 is read "weights as published, on the
pinned commit's reader", not with the author's own command, and the write-up says so.

## Added 23 Dec 2026, 08:34 IST (one-block probe without a mesh; after the stock model's result on it, before either fine-tune has read it)

This is a side probe. It is not part of the rules above and cannot change the verdict.

What it is. One 256-voxel block of PHerc. 0343 that holds part of letter 5. The block is cut into stacks of planes along the
sheet's normal, each stack is read by the ordinary reader, and the result is written back into the block and compared, on the
held-out mesh, with the ordinary read of the same pixels. Both frames below take the sheet normal from the held-out mesh. That
makes this a diagnostic of the reader, not a method.

- Frame A: text rows level (the mesh's own row and column directions).
- Frame B: "up" is the scroll's long axis projected onto the sheet. That is all a method without a mesh could know. It leaves
  the text about 15 to 20 degrees off level.

Seen so far, stock model only: frame A agrees with the ordinary read at r = 0.60 and calls 1.8 per cent ink in the blank
layer order; frame B agrees at r = 0.38 and calls 18.9 per cent ink in the blank layer order.

To run: the same two frames read by `ctl` and by `rot` (seed 42, step 3,000).

How it will be read. "The rotation fine-tune helps here" if, in frame B, its share at 128 or more in the blank layer order
is at most half of the control's, and its r with the ordinary read is not more than 0.05 below the control's. Anything else
is "no help shown".

One block, one letter. Reported as a single example whatever the outcome, never as a rate.

## Added 23 Dec 2026, 08:38 IST (same side probe: a third frame, taken from the block alone)

Frame C: no mesh at all. The sheet normal at each read position comes from a local structure tensor of the block
(gradient at sigma 2, averaged at rho 24), and "up" is the scroll's long axis projected onto the sheet, as in frame B.

A caution that goes with any number from frame C: sigma and rho were picked on this same block, by comparing six settings
with the held-out mesh at eleven points (median error 4.4 degrees, largest 6.6). So frame C is tuned on the block it is
tested on. It shows whether the idea can work here. It does not show that it works elsewhere.

To run: frame C with the stock model and with `rot`. Reported next to frames A and B, with the same two numbers
(r with the ordinary read; share at 128 or more in the blank layer order). No pass or fail rule.
