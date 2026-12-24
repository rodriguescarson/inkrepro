rows read 224; expected 64; missing none

PHerc0343  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  17.8 |   3.3 |  28.3 |   7.7 |  45.4 |  26.8 |  50.3 |  26.2 |
| b43 |  16.8 |   4.8 |  27.8 |   9.9 |  43.6 |  21.0 |  48.6 |  27.1 |
| ctl |  22.4 |   7.6 |  34.2 |  16.4 |  53.7 |  41.7 |  57.1 |  42.7 |
| rot |  29.1 |   9.4 |  35.1 |  10.2 |  40.2 |  18.0 |  44.8 |  19.3 |

PHerc0343  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   7.3 |   8.0 |   0.9 |  11.2 |  11.7 |   1.0 |  17.6 |  20.4 |   1.3 |  19.6 |  23.8 |   1.2 |
| b43 |   6.7 |   7.4 |   0.9 |  10.2 |  10.5 |   0.9 |  15.3 |  18.1 |   0.5 |  17.4 |  18.7 |   0.6 |
| ctl |  10.4 |   9.1 |   1.1 |  16.8 |  15.2 |   1.6 |  28.0 |  26.2 |   2.5 |  28.9 |  30.3 |   2.3 |
| rot |  10.3 |  12.8 |   1.7 |  13.4 |  16.5 |   1.7 |  17.8 |  18.7 |   1.5 |  18.7 |  20.7 |   1.2 |

PHerc0211  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  25.3 |   4.3 |  36.8 |  10.8 |  56.5 |  28.5 |  60.8 |  37.3 |
| b43 |  28.5 |   5.8 |  38.3 |  12.7 |  59.0 |  35.2 |  65.4 |  43.0 |
| ctl |  29.7 |   8.9 |  37.4 |  18.3 |  59.1 |  42.8 |  64.3 |  48.0 |
| rot |  41.5 |  11.6 |  45.1 |  15.7 |  56.0 |  24.4 |  59.0 |  30.0 |

PHerc0211  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   1.8 |   8.9 |   0.7 |   3.0 |  16.5 |   1.7 |   6.1 |  29.3 |   2.3 |  10.7 |  31.9 |   2.3 |
| b43 |   1.0 |  10.3 |   0.9 |   3.1 |  17.2 |   2.0 |   6.1 |  29.9 |   2.5 |  19.2 |  33.3 |   1.9 |
| ctl |   2.6 |  12.2 |   1.3 |   4.0 |  18.3 |   2.3 |   6.5 |  32.4 |   3.0 |  14.2 |  37.0 |   3.1 |
| rot |   3.0 |  22.0 |   2.9 |   2.0 |  24.5 |   3.7 |   4.4 |  30.8 |   4.1 |   8.1 |  33.5 |   3.4 |

Seed noise floor: |base (seed 42) - b43 (seed 43)|, points
  PHerc0343  W: 1.0, 0.5, 1.8, 1.7 (max 1.8)   Bk: 1.5, 2.2, 5.8, 0.9 (max 5.8)
  PHerc0211  W: 3.2, 1.5, 2.5, 4.6 (max 4.6)   Bk: 1.5, 1.9, 6.7, 5.7 (max 6.7)

Does ctl still show the failure? (ctl Bk at 30° at least 2 x its level value)
  PHerc0343  ctl Bk 30° 41.7 vs 2 x level 15.2: yes
  PHerc0211  ctl Bk 30° 42.8 vs 2 x level 17.8: yes

P1 false ink when tilted: rot Bk <= half of ctl Bk at 30° and 45°
  PHerc0343 30°: rot 18.0 vs ctl 41.7 (half = 20.8) PASS; gap +23.7 points, seed floor 5.8
  PHerc0343 45°: rot 19.3 vs ctl 42.7 (half = 21.3) PASS; gap +23.4 points, seed floor 5.8
  PHerc0211 30°: rot 24.4 vs ctl 42.8 (half = 21.4) FAIL; gap +18.4 points, seed floor 6.7
  PHerc0211 45°: rot 30.0 vs ctl 48.0 (half = 24.0) FAIL; gap +18.0 points, seed floor 6.7
P2 tilt no longer matters: rot Bk at 30°/45° <= 2 x own level Bk + 2 points
  PHerc0343 30°: rot 18.0 vs limit 20.8 PASS
  PHerc0343 45°: rot 19.3 vs limit 20.8 PASS
  PHerc0211 30°: rot 24.4 vs limit 25.2 PASS
  PHerc0211 45°: rot 30.0 vs limit 25.2 FAIL
G1 no harm when level: rot W(0) >= 0.8 x ctl W(0), and rot Bk(0) <= ctl Bk(0) + 2 points
  PHerc0343: W rot 29.1 vs 0.8 x ctl 17.9; Bk rot 9.4 vs ctl + 2 = 9.6 PASS
  PHerc0211: W rot 41.5 vs 0.8 x ctl 23.8; Bk rot 11.6 vs ctl + 2 = 10.9 FAIL
G2 the written face is still read: rot (W - Bk) at 30°/45° >= 0.8 x own level (W - Bk)
  PHerc0343 30°: 22.2 vs 0.8 x 19.7 = 15.8 PASS
  PHerc0343 45°: 25.5 vs 0.8 x 19.7 = 15.8 PASS
  PHerc0211 30°: 31.6 vs 0.8 x 29.9 = 23.9 PASS
  PHerc0211 45°: 29.0 vs 0.8 x 29.9 = 23.9 PASS

VERDICT by the frozen rules: PARTIAL (P1 holds on some comparisons only)
  P2 not all pass; G2 all pass

Against the existing method (PR #2664, read upright = base at 0°): rot at each tilt vs base at 0°
  PHerc0343  base@0°: W 17.8 Bk 3.3 | rot 0°: W 29.1 Bk 9.4 | 15°: W 35.1 Bk 10.2 | 30°: W 40.2 Bk 18.0 | 45°: W 44.8 Bk 19.3
  PHerc0211  base@0°: W 25.3 Bk 4.3 | rot 0°: W 41.5 Bk 11.6 | 15°: W 45.1 Bk 15.7 | 30°: W 56.0 Bk 24.4 | 45°: W 59.0 Bk 30.0

PHerc0211 written face: Pearson r with the winner's reference map, and AUC ink vs blank
  base  0°: r +0.387 auc 0.775 | 15°: r +0.363 auc 0.824 | 30°: r +0.248 auc 0.889 | 45°: r +0.224 auc 0.845
  b43   0°: r +0.403 auc 0.763 | 15°: r +0.361 auc 0.809 | 30°: r +0.261 auc 0.867 | 45°: r +0.208 auc 0.805
  ctl   0°: r +0.353 auc 0.798 | 15°: r +0.320 auc 0.767 | 30°: r +0.228 auc 0.853 | 45°: r +0.200 auc 0.829
  rot   0°: r +0.416 auc 0.801 | 15°: r +0.395 auc 0.834 | 30°: r +0.383 auc 0.855 | 45°: r +0.370 auc 0.836
