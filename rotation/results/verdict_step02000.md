rows read 160; expected 64; missing none

PHerc0343  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  17.8 |   3.3 |  28.3 |   7.7 |  45.4 |  26.8 |  50.3 |  26.2 |
| b43 |  16.8 |   4.8 |  27.8 |   9.9 |  43.6 |  21.0 |  48.6 |  27.1 |
| ctl |  20.0 |   6.0 |  34.4 |  15.0 |  52.8 |  38.2 |  55.4 |  37.7 |
| rot |  32.1 |   7.9 |  35.6 |   9.2 |  39.4 |  17.2 |  44.2 |  20.3 |

PHerc0343  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   7.3 |   8.0 |   0.9 |  11.2 |  11.7 |   1.0 |  17.6 |  20.4 |   1.3 |  19.6 |  23.8 |   1.2 |
| b43 |   6.7 |   7.4 |   0.9 |  10.2 |  10.5 |   0.9 |  15.3 |  18.1 |   0.5 |  17.4 |  18.7 |   0.6 |
| ctl |  10.7 |   8.4 |   0.9 |  17.2 |  15.5 |   1.3 |  27.0 |  25.0 |   1.7 |  27.5 |  28.6 |   1.7 |
| rot |  11.9 |  15.0 |   1.8 |  14.6 |  17.3 |   1.6 |  17.4 |  18.9 |   1.3 |  19.1 |  20.8 |   1.3 |

PHerc0211  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  25.3 |   4.3 |  36.8 |  10.8 |  56.5 |  28.5 |  60.8 |  37.3 |
| b43 |  28.5 |   5.8 |  38.3 |  12.7 |  59.0 |  35.2 |  65.4 |  43.0 |
| ctl |  30.1 |   8.6 |  39.6 |  17.7 |  59.4 |  39.5 |  64.2 |  44.3 |
| rot |  44.2 |  11.8 |  47.0 |  16.6 |  55.5 |  24.3 |  59.1 |  30.9 |

PHerc0211  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   1.8 |   8.9 |   0.7 |   3.0 |  16.5 |   1.7 |   6.1 |  29.3 |   2.3 |  10.7 |  31.9 |   2.3 |
| b43 |   1.0 |  10.3 |   0.9 |   3.1 |  17.2 |   2.0 |   6.1 |  29.9 |   2.5 |  19.2 |  33.3 |   1.9 |
| ctl |   6.5 |  12.9 |   0.8 |   5.6 |  19.4 |   2.1 |   8.5 |  32.6 |   2.5 |  20.6 |  35.2 |   2.4 |
| rot |   4.6 |  23.3 |   3.0 |   2.3 |  25.4 |   3.8 |   2.6 |  30.5 |   3.7 |   0.9 |  33.6 |   3.2 |

Seed noise floor: |base (seed 42) - b43 (seed 43)|, points
  PHerc0343  W: 1.0, 0.5, 1.8, 1.7 (max 1.8)   Bk: 1.5, 2.2, 5.8, 0.9 (max 5.8)
  PHerc0211  W: 3.2, 1.5, 2.5, 4.6 (max 4.6)   Bk: 1.5, 1.9, 6.7, 5.7 (max 6.7)

Does ctl still show the failure? (ctl Bk at 30° at least 2 x its level value)
  PHerc0343  ctl Bk 30° 38.2 vs 2 x level 12.0: yes
  PHerc0211  ctl Bk 30° 39.5 vs 2 x level 17.2: yes

P1 false ink when tilted: rot Bk <= half of ctl Bk at 30° and 45°
  PHerc0343 30°: rot 17.2 vs ctl 38.2 (half = 19.1) PASS; gap +21.0 points, seed floor 5.8
  PHerc0343 45°: rot 20.3 vs ctl 37.7 (half = 18.9) FAIL; gap +17.4 points, seed floor 5.8
  PHerc0211 30°: rot 24.3 vs ctl 39.5 (half = 19.8) FAIL; gap +15.2 points, seed floor 6.7
  PHerc0211 45°: rot 30.9 vs ctl 44.3 (half = 22.1) FAIL; gap +13.4 points, seed floor 6.7
P2 tilt no longer matters: rot Bk at 30°/45° <= 2 x own level Bk + 2 points
  PHerc0343 30°: rot 17.2 vs limit 17.8 PASS
  PHerc0343 45°: rot 20.3 vs limit 17.8 FAIL
  PHerc0211 30°: rot 24.3 vs limit 25.6 PASS
  PHerc0211 45°: rot 30.9 vs limit 25.6 FAIL
G1 no harm when level: rot W(0) >= 0.8 x ctl W(0), and rot Bk(0) <= ctl Bk(0) + 2 points
  PHerc0343: W rot 32.1 vs 0.8 x ctl 16.0; Bk rot 7.9 vs ctl + 2 = 8.0 PASS
  PHerc0211: W rot 44.2 vs 0.8 x ctl 24.1; Bk rot 11.8 vs ctl + 2 = 10.6 FAIL
G2 the written face is still read: rot (W - Bk) at 30°/45° >= 0.8 x own level (W - Bk)
  PHerc0343 30°: 22.2 vs 0.8 x 24.2 = 19.4 PASS
  PHerc0343 45°: 23.9 vs 0.8 x 24.2 = 19.4 PASS
  PHerc0211 30°: 31.2 vs 0.8 x 32.4 = 25.9 PASS
  PHerc0211 45°: 28.2 vs 0.8 x 32.4 = 25.9 PASS

VERDICT by the frozen rules: PARTIAL (P1 holds on some comparisons only)
  P2 not all pass; G2 all pass

Against the existing method (PR #2664, read upright = base at 0°): rot at each tilt vs base at 0°
  PHerc0343  base@0°: W 17.8 Bk 3.3 | rot 0°: W 32.1 Bk 7.9 | 15°: W 35.6 Bk 9.2 | 30°: W 39.4 Bk 17.2 | 45°: W 44.2 Bk 20.3
  PHerc0211  base@0°: W 25.3 Bk 4.3 | rot 0°: W 44.2 Bk 11.8 | 15°: W 47.0 Bk 16.6 | 30°: W 55.5 Bk 24.3 | 45°: W 59.1 Bk 30.9

PHerc0211 written face: Pearson r with the winner's reference map, and AUC ink vs blank
  base  0°: r +0.387 auc 0.775 | 15°: r +0.363 auc 0.824 | 30°: r +0.248 auc 0.889 | 45°: r +0.224 auc 0.845
  b43   0°: r +0.403 auc 0.763 | 15°: r +0.361 auc 0.809 | 30°: r +0.261 auc 0.867 | 45°: r +0.208 auc 0.805
  ctl   0°: r +0.376 auc 0.724 | 15°: r +0.329 auc 0.760 | 30°: r +0.221 auc 0.842 | 45°: r +0.199 auc 0.786
  rot   0°: r +0.422 auc 0.842 | 15°: r +0.392 auc 0.853 | 30°: r +0.378 auc 0.885 | 45°: r +0.376 auc 0.903
