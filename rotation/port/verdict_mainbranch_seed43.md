rows read 224; expected 64; missing none

PHerc0343  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  17.8 |   3.3 |  28.3 |   7.7 |  45.4 |  26.8 |  50.3 |  26.2 |
| b43 |  16.8 |   4.8 |  27.8 |   9.9 |  43.6 |  21.0 |  48.6 |  27.1 |
| ctl |  19.8 |   6.9 |  32.6 |  14.4 |  51.0 |  35.7 |  52.2 |  34.1 |
| rot |  27.9 |   7.1 |  32.6 |   7.8 |  38.5 |  15.0 |  43.1 |  15.4 |

PHerc0343  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   7.3 |   8.0 |   0.9 |  11.2 |  11.7 |   1.0 |  17.6 |  20.4 |   1.3 |  19.6 |  23.8 |   1.2 |
| b43 |   6.7 |   7.4 |   0.9 |  10.2 |  10.5 |   0.9 |  15.3 |  18.1 |   0.5 |  17.4 |  18.7 |   0.6 |
| ctl |   9.7 |   7.7 |   0.8 |  16.2 |  13.5 |   1.1 |  27.5 |  23.7 |   1.7 |  27.3 |  26.7 |   1.8 |
| rot |   9.9 |  12.2 |   1.0 |  12.6 |  14.9 |   1.3 |  16.1 |  17.9 |   0.9 |  16.7 |  20.4 |   0.8 |

PHerc0211  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  25.3 |   4.3 |  36.8 |  10.8 |  56.5 |  28.5 |  60.8 |  37.3 |
| b43 |  28.5 |   5.8 |  38.3 |  12.7 |  59.0 |  35.2 |  65.4 |  43.0 |
| ctl |  29.4 |   8.4 |  38.9 |  17.6 |  58.0 |  41.4 |  62.2 |  43.6 |
| rot |  40.9 |  10.2 |  46.2 |  14.6 |  54.7 |  22.7 |  57.3 |  25.2 |

PHerc0211  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   1.8 |   8.9 |   0.7 |   3.0 |  16.5 |   1.7 |   6.1 |  29.3 |   2.3 |  10.7 |  31.9 |   2.3 |
| b43 |   1.0 |  10.3 |   0.9 |   3.1 |  17.2 |   2.0 |   6.1 |  29.9 |   2.5 |  19.2 |  33.3 |   1.9 |
| ctl |   3.2 |  12.4 |   1.2 |   4.5 |  19.0 |   2.0 |   6.3 |  32.8 |   2.8 |   9.0 |  34.6 |   2.2 |
| rot |   2.8 |  21.9 |   2.4 |   3.6 |  23.9 |   2.8 |   5.4 |  30.5 |   2.8 |   5.3 |  32.9 |   2.1 |

Seed noise floor: |base (seed 42) - b43 (seed 43)|, points
  PHerc0343  W: 1.0, 0.5, 1.8, 1.7 (max 1.8)   Bk: 1.5, 2.2, 5.8, 0.9 (max 5.8)
  PHerc0211  W: 3.2, 1.5, 2.5, 4.6 (max 4.6)   Bk: 1.5, 1.9, 6.7, 5.7 (max 6.7)

Does ctl still show the failure? (ctl Bk at 30° at least 2 x its level value)
  PHerc0343  ctl Bk 30° 35.7 vs 2 x level 13.8: yes
  PHerc0211  ctl Bk 30° 41.4 vs 2 x level 16.8: yes

P1 false ink when tilted: rot Bk <= half of ctl Bk at 30° and 45°
  PHerc0343 30°: rot 15.0 vs ctl 35.7 (half = 17.8) PASS; gap +20.7 points, seed floor 5.8
  PHerc0343 45°: rot 15.4 vs ctl 34.1 (half = 17.1) PASS; gap +18.7 points, seed floor 5.8
  PHerc0211 30°: rot 22.7 vs ctl 41.4 (half = 20.7) FAIL; gap +18.7 points, seed floor 6.7
  PHerc0211 45°: rot 25.2 vs ctl 43.6 (half = 21.8) FAIL; gap +18.4 points, seed floor 6.7
P2 tilt no longer matters: rot Bk at 30°/45° <= 2 x own level Bk + 2 points
  PHerc0343 30°: rot 15.0 vs limit 16.2 PASS
  PHerc0343 45°: rot 15.4 vs limit 16.2 PASS
  PHerc0211 30°: rot 22.7 vs limit 22.4 FAIL
  PHerc0211 45°: rot 25.2 vs limit 22.4 FAIL
G1 no harm when level: rot W(0) >= 0.8 x ctl W(0), and rot Bk(0) <= ctl Bk(0) + 2 points
  PHerc0343: W rot 27.9 vs 0.8 x ctl 15.8; Bk rot 7.1 vs ctl + 2 = 8.9 PASS
  PHerc0211: W rot 40.9 vs 0.8 x ctl 23.5; Bk rot 10.2 vs ctl + 2 = 10.4 PASS
G2 the written face is still read: rot (W - Bk) at 30°/45° >= 0.8 x own level (W - Bk)
  PHerc0343 30°: 23.5 vs 0.8 x 20.8 = 16.6 PASS
  PHerc0343 45°: 27.7 vs 0.8 x 20.8 = 16.6 PASS
  PHerc0211 30°: 32.0 vs 0.8 x 30.7 = 24.6 PASS
  PHerc0211 45°: 32.1 vs 0.8 x 30.7 = 24.6 PASS

VERDICT by the frozen rules: PARTIAL (P1 holds on some comparisons only)
  P2 not all pass; G2 all pass

Against the existing method (PR #2664, read upright = base at 0°): rot at each tilt vs base at 0°
  PHerc0343  base@0°: W 17.8 Bk 3.3 | rot 0°: W 27.9 Bk 7.1 | 15°: W 32.6 Bk 7.8 | 30°: W 38.5 Bk 15.0 | 45°: W 43.1 Bk 15.4
  PHerc0211  base@0°: W 25.3 Bk 4.3 | rot 0°: W 40.9 Bk 10.2 | 15°: W 46.2 Bk 14.6 | 30°: W 54.7 Bk 22.7 | 45°: W 57.3 Bk 25.2

PHerc0211 written face: Pearson r with the winner's reference map, and AUC ink vs blank
  base  0°: r +0.387 auc 0.775 | 15°: r +0.363 auc 0.824 | 30°: r +0.248 auc 0.889 | 45°: r +0.224 auc 0.845
  b43   0°: r +0.403 auc 0.763 | 15°: r +0.361 auc 0.809 | 30°: r +0.261 auc 0.867 | 45°: r +0.208 auc 0.805
  ctl   0°: r +0.359 auc 0.794 | 15°: r +0.316 auc 0.804 | 30°: r +0.204 auc 0.870 | 45°: r +0.197 auc 0.855
  rot   0°: r +0.413 auc 0.775 | 15°: r +0.396 auc 0.813 | 30°: r +0.364 auc 0.853 | 45°: r +0.361 auc 0.843
