rows read 160; expected 64; missing none

PHerc0343  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  17.8 |   3.3 |  28.3 |   7.7 |  45.4 |  26.8 |  50.3 |  26.2 |
| b43 |  16.8 |   4.8 |  27.8 |   9.9 |  43.6 |  21.0 |  48.6 |  27.1 |
| ctl |  19.6 |   6.1 |  32.0 |  13.4 |  49.9 |  33.6 |  53.1 |  34.2 |
| rot |  25.6 |   6.7 |  30.2 |   7.2 |  35.8 |  14.9 |  42.0 |  16.0 |

PHerc0343  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   7.3 |   8.0 |   0.9 |  11.2 |  11.7 |   1.0 |  17.6 |  20.4 |   1.3 |  19.6 |  23.8 |   1.2 |
| b43 |   6.7 |   7.4 |   0.9 |  10.2 |  10.5 |   0.9 |  15.3 |  18.1 |   0.5 |  17.4 |  18.7 |   0.6 |
| ctl |   9.8 |   7.7 |   0.9 |  16.3 |  14.4 |   1.4 |  25.9 |  23.5 |   1.5 |  27.3 |  26.9 |   1.5 |
| rot |   9.1 |  11.4 |   1.1 |  12.3 |  13.7 |   1.1 |  14.6 |  15.6 |   0.8 |  15.4 |  18.5 |   0.9 |

PHerc0211  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  25.3 |   4.3 |  36.8 |  10.8 |  56.5 |  28.5 |  60.8 |  37.3 |
| b43 |  28.5 |   5.8 |  38.3 |  12.7 |  59.0 |  35.2 |  65.4 |  43.0 |
| ctl |  28.7 |   7.1 |  37.3 |  14.7 |  55.7 |  35.9 |  59.5 |  38.9 |
| rot |  38.8 |   9.0 |  44.4 |  13.4 |  53.0 |  20.5 |  56.0 |  24.4 |

PHerc0211  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   1.8 |   8.9 |   0.7 |   3.0 |  16.5 |   1.7 |   6.1 |  29.3 |   2.3 |  10.7 |  31.9 |   2.3 |
| b43 |   1.0 |  10.3 |   0.9 |   3.1 |  17.2 |   2.0 |   6.1 |  29.9 |   2.5 |  19.2 |  33.3 |   1.9 |
| ctl |   4.4 |  12.4 |   1.3 |   3.7 |  17.9 |   2.1 |   5.5 |  30.9 |   2.5 |   7.8 |  32.5 |   2.1 |
| rot |   4.2 |  21.1 |   2.6 |   4.4 |  23.0 |   3.2 |   3.2 |  29.2 |   3.2 |   4.6 |  31.2 |   2.4 |

Seed noise floor: |base (seed 42) - b43 (seed 43)|, points
  PHerc0343  W: 1.0, 0.5, 1.8, 1.7 (max 1.8)   Bk: 1.5, 2.2, 5.8, 0.9 (max 5.8)
  PHerc0211  W: 3.2, 1.5, 2.5, 4.6 (max 4.6)   Bk: 1.5, 1.9, 6.7, 5.7 (max 6.7)

Does ctl still show the failure? (ctl Bk at 30° at least 2 x its level value)
  PHerc0343  ctl Bk 30° 33.6 vs 2 x level 12.2: yes
  PHerc0211  ctl Bk 30° 35.9 vs 2 x level 14.2: yes

P1 false ink when tilted: rot Bk <= half of ctl Bk at 30° and 45°
  PHerc0343 30°: rot 14.9 vs ctl 33.6 (half = 16.8) PASS; gap +18.7 points, seed floor 5.8
  PHerc0343 45°: rot 16.0 vs ctl 34.2 (half = 17.1) PASS; gap +18.2 points, seed floor 5.8
  PHerc0211 30°: rot 20.5 vs ctl 35.9 (half = 17.9) FAIL; gap +15.4 points, seed floor 6.7
  PHerc0211 45°: rot 24.4 vs ctl 38.9 (half = 19.4) FAIL; gap +14.5 points, seed floor 6.7
P2 tilt no longer matters: rot Bk at 30°/45° <= 2 x own level Bk + 2 points
  PHerc0343 30°: rot 14.9 vs limit 15.4 PASS
  PHerc0343 45°: rot 16.0 vs limit 15.4 FAIL
  PHerc0211 30°: rot 20.5 vs limit 20.0 FAIL
  PHerc0211 45°: rot 24.4 vs limit 20.0 FAIL
G1 no harm when level: rot W(0) >= 0.8 x ctl W(0), and rot Bk(0) <= ctl Bk(0) + 2 points
  PHerc0343: W rot 25.6 vs 0.8 x ctl 15.7; Bk rot 6.7 vs ctl + 2 = 8.1 PASS
  PHerc0211: W rot 38.8 vs 0.8 x ctl 23.0; Bk rot 9.0 vs ctl + 2 = 9.1 PASS
G2 the written face is still read: rot (W - Bk) at 30°/45° >= 0.8 x own level (W - Bk)
  PHerc0343 30°: 20.9 vs 0.8 x 18.9 = 15.1 PASS
  PHerc0343 45°: 26.0 vs 0.8 x 18.9 = 15.1 PASS
  PHerc0211 30°: 32.5 vs 0.8 x 29.8 = 23.8 PASS
  PHerc0211 45°: 31.6 vs 0.8 x 29.8 = 23.8 PASS

VERDICT by the frozen rules: PARTIAL (P1 holds on some comparisons only)
  P2 not all pass; G2 all pass

Against the existing method (PR #2664, read upright = base at 0°): rot at each tilt vs base at 0°
  PHerc0343  base@0°: W 17.8 Bk 3.3 | rot 0°: W 25.6 Bk 6.7 | 15°: W 30.2 Bk 7.2 | 30°: W 35.8 Bk 14.9 | 45°: W 42.0 Bk 16.0
  PHerc0211  base@0°: W 25.3 Bk 4.3 | rot 0°: W 38.8 Bk 9.0 | 15°: W 44.4 Bk 13.4 | 30°: W 53.0 Bk 20.5 | 45°: W 56.0 Bk 24.4

PHerc0211 written face: Pearson r with the winner's reference map, and AUC ink vs blank
  base  0°: r +0.387 auc 0.775 | 15°: r +0.363 auc 0.824 | 30°: r +0.248 auc 0.889 | 45°: r +0.224 auc 0.845
  b43   0°: r +0.403 auc 0.763 | 15°: r +0.361 auc 0.809 | 30°: r +0.261 auc 0.867 | 45°: r +0.208 auc 0.805
  ctl   0°: r +0.358 auc 0.754 | 15°: r +0.325 auc 0.779 | 30°: r +0.217 auc 0.859 | 45°: r +0.201 auc 0.869
  rot   0°: r +0.405 auc 0.772 | 15°: r +0.400 auc 0.787 | 30°: r +0.374 auc 0.838 | 45°: r +0.363 auc 0.839
