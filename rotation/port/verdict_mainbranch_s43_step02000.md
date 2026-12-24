rows read 224; expected 64; missing none

PHerc0343  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  17.8 |   3.3 |  28.3 |   7.7 |  45.4 |  26.8 |  50.3 |  26.2 |
| b43 |  16.8 |   4.8 |  27.8 |   9.9 |  43.6 |  21.0 |  48.6 |  27.1 |
| ctl |  20.5 |   6.7 |  34.5 |  14.7 |  52.7 |  36.8 |  55.9 |  35.1 |
| rot |  24.5 |   5.3 |  29.0 |   5.8 |  36.1 |  11.8 |  39.1 |  13.2 |

PHerc0343  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   7.3 |   8.0 |   0.9 |  11.2 |  11.7 |   1.0 |  17.6 |  20.4 |   1.3 |  19.6 |  23.8 |   1.2 |
| b43 |   6.7 |   7.4 |   0.9 |  10.2 |  10.5 |   0.9 |  15.3 |  18.1 |   0.5 |  17.4 |  18.7 |   0.6 |
| ctl |  10.1 |   8.2 |   0.8 |  16.2 |  15.2 |   1.2 |  28.1 |  26.4 |   2.0 |  28.8 |  29.1 |   1.9 |
| rot |   7.8 |   9.8 |   0.8 |  10.2 |  12.8 |   1.0 |  12.8 |  15.8 |   0.7 |  13.7 |  17.9 |   0.6 |

PHerc0211  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  25.3 |   4.3 |  36.8 |  10.8 |  56.5 |  28.5 |  60.8 |  37.3 |
| b43 |  28.5 |   5.8 |  38.3 |  12.7 |  59.0 |  35.2 |  65.4 |  43.0 |
| ctl |  30.3 |   9.1 |  40.2 |  18.9 |  61.1 |  43.1 |  64.5 |  45.9 |
| rot |  39.0 |   8.7 |  44.0 |  13.5 |  53.8 |  21.6 |  57.1 |  22.8 |

PHerc0211  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   1.8 |   8.9 |   0.7 |   3.0 |  16.5 |   1.7 |   6.1 |  29.3 |   2.3 |  10.7 |  31.9 |   2.3 |
| b43 |   1.0 |  10.3 |   0.9 |   3.1 |  17.2 |   2.0 |   6.1 |  29.9 |   2.5 |  19.2 |  33.3 |   1.9 |
| ctl |   2.2 |  13.8 |   1.3 |   2.7 |  20.2 |   2.1 |   5.5 |  34.9 |   3.1 |   6.3 |  37.7 |   2.6 |
| rot |   5.5 |  19.6 |   2.1 |   3.7 |  22.5 |   2.6 |   3.4 |  28.7 |   3.0 |   4.3 |  31.9 |   2.3 |

Seed noise floor: |base (seed 42) - b43 (seed 43)|, points
  PHerc0343  W: 1.0, 0.5, 1.8, 1.7 (max 1.8)   Bk: 1.5, 2.2, 5.8, 0.9 (max 5.8)
  PHerc0211  W: 3.2, 1.5, 2.5, 4.6 (max 4.6)   Bk: 1.5, 1.9, 6.7, 5.7 (max 6.7)

Does ctl still show the failure? (ctl Bk at 30° at least 2 x its level value)
  PHerc0343  ctl Bk 30° 36.8 vs 2 x level 13.4: yes
  PHerc0211  ctl Bk 30° 43.1 vs 2 x level 18.2: yes

P1 false ink when tilted: rot Bk <= half of ctl Bk at 30° and 45°
  PHerc0343 30°: rot 11.8 vs ctl 36.8 (half = 18.4) PASS; gap +25.0 points, seed floor 5.8
  PHerc0343 45°: rot 13.2 vs ctl 35.1 (half = 17.5) PASS; gap +21.9 points, seed floor 5.8
  PHerc0211 30°: rot 21.6 vs ctl 43.1 (half = 21.6) FAIL; gap +21.5 points, seed floor 6.7
  PHerc0211 45°: rot 22.8 vs ctl 45.9 (half = 22.9) PASS; gap +23.1 points, seed floor 6.7
P2 tilt no longer matters: rot Bk at 30°/45° <= 2 x own level Bk + 2 points
  PHerc0343 30°: rot 11.8 vs limit 12.6 PASS
  PHerc0343 45°: rot 13.2 vs limit 12.6 FAIL
  PHerc0211 30°: rot 21.6 vs limit 19.4 FAIL
  PHerc0211 45°: rot 22.8 vs limit 19.4 FAIL
G1 no harm when level: rot W(0) >= 0.8 x ctl W(0), and rot Bk(0) <= ctl Bk(0) + 2 points
  PHerc0343: W rot 24.5 vs 0.8 x ctl 16.4; Bk rot 5.3 vs ctl + 2 = 8.7 PASS
  PHerc0211: W rot 39.0 vs 0.8 x ctl 24.2; Bk rot 8.7 vs ctl + 2 = 11.1 PASS
G2 the written face is still read: rot (W - Bk) at 30°/45° >= 0.8 x own level (W - Bk)
  PHerc0343 30°: 24.3 vs 0.8 x 19.2 = 15.4 PASS
  PHerc0343 45°: 25.9 vs 0.8 x 19.2 = 15.4 PASS
  PHerc0211 30°: 32.2 vs 0.8 x 30.3 = 24.2 PASS
  PHerc0211 45°: 34.3 vs 0.8 x 30.3 = 24.2 PASS

VERDICT by the frozen rules: PARTIAL (P1 holds on some comparisons only)
  P2 not all pass; G2 all pass

Against the existing method (PR #2664, read upright = base at 0°): rot at each tilt vs base at 0°
  PHerc0343  base@0°: W 17.8 Bk 3.3 | rot 0°: W 24.5 Bk 5.3 | 15°: W 29.0 Bk 5.8 | 30°: W 36.1 Bk 11.8 | 45°: W 39.1 Bk 13.2
  PHerc0211  base@0°: W 25.3 Bk 4.3 | rot 0°: W 39.0 Bk 8.7 | 15°: W 44.0 Bk 13.5 | 30°: W 53.8 Bk 21.6 | 45°: W 57.1 Bk 22.8

PHerc0211 written face: Pearson r with the winner's reference map, and AUC ink vs blank
  base  0°: r +0.387 auc 0.775 | 15°: r +0.363 auc 0.824 | 30°: r +0.248 auc 0.889 | 45°: r +0.224 auc 0.845
  b43   0°: r +0.403 auc 0.763 | 15°: r +0.361 auc 0.809 | 30°: r +0.261 auc 0.867 | 45°: r +0.208 auc 0.805
  ctl   0°: r +0.361 auc 0.818 | 15°: r +0.319 auc 0.841 | 30°: r +0.218 auc 0.893 | 45°: r +0.208 auc 0.886
  rot   0°: r +0.430 auc 0.754 | 15°: r +0.416 auc 0.789 | 30°: r +0.383 auc 0.844 | 45°: r +0.383 auc 0.848
