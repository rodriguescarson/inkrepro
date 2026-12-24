rows read 64; expected 64; missing none

PHerc0343  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  17.8 |   3.3 |  28.3 |   7.7 |  45.4 |  26.8 |  50.3 |  26.2 |
| b43 |  16.8 |   4.8 |  27.8 |   9.9 |  43.6 |  21.0 |  48.6 |  27.1 |
| ctl |  20.8 |   6.4 |  31.0 |  13.8 |  47.1 |  34.9 |  50.7 |  34.0 |
| rot |  28.6 |   8.7 |  31.3 |   8.4 |  37.5 |  16.1 |  44.1 |  16.6 |

PHerc0343  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   7.3 |   8.0 |   0.9 |  11.2 |  11.7 |   1.0 |  17.6 |  20.4 |   1.3 |  19.6 |  23.8 |   1.2 |
| b43 |   6.7 |   7.4 |   0.9 |  10.2 |  10.5 |   0.9 |  15.3 |  18.1 |   0.5 |  17.4 |  18.7 |   0.6 |
| ctl |  10.2 |   8.8 |   1.2 |  16.5 |  13.8 |   1.4 |  26.5 |  22.8 |   1.8 |  27.5 |  24.2 |   1.6 |
| rot |  10.7 |  12.8 |   1.1 |  13.4 |  14.4 |   1.2 |  16.1 |  17.1 |   0.9 |  17.2 |  20.0 |   0.9 |

PHerc0211  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  25.3 |   4.3 |  36.8 |  10.8 |  56.5 |  28.5 |  60.8 |  37.3 |
| b43 |  28.5 |   5.8 |  38.3 |  12.7 |  59.0 |  35.2 |  65.4 |  43.0 |
| ctl |  28.5 |   8.1 |  37.1 |  15.2 |  54.9 |  36.2 |  59.3 |  42.5 |
| rot |  42.9 |  11.4 |  46.0 |  15.8 |  54.7 |  23.2 |  58.8 |  27.0 |

PHerc0211  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   1.8 |   8.9 |   0.7 |   3.0 |  16.5 |   1.7 |   6.1 |  29.3 |   2.3 |  10.7 |  31.9 |   2.3 |
| b43 |   1.0 |  10.3 |   0.9 |   3.1 |  17.2 |   2.0 |   6.1 |  29.9 |   2.5 |  19.2 |  33.3 |   1.9 |
| ctl |   3.9 |  12.0 |   1.0 |   4.2 |  17.7 |   2.1 |   7.0 |  29.5 |   2.6 |  12.7 |  30.7 |   2.1 |
| rot |   2.1 |  23.7 |   2.8 |   1.9 |  25.1 |   3.5 |   2.0 |  30.6 |   3.4 |   4.4 |  34.2 |   2.7 |

Seed noise floor: |base (seed 42) - b43 (seed 43)|, points
  PHerc0343  W: 1.0, 0.5, 1.8, 1.7 (max 1.8)   Bk: 1.5, 2.2, 5.8, 0.9 (max 5.8)
  PHerc0211  W: 3.2, 1.5, 2.5, 4.6 (max 4.6)   Bk: 1.5, 1.9, 6.7, 5.7 (max 6.7)

Does ctl still show the failure? (ctl Bk at 30° at least 2 x its level value)
  PHerc0343  ctl Bk 30° 34.9 vs 2 x level 12.8: yes
  PHerc0211  ctl Bk 30° 36.2 vs 2 x level 16.2: yes

P1 false ink when tilted: rot Bk <= half of ctl Bk at 30° and 45°
  PHerc0343 30°: rot 16.1 vs ctl 34.9 (half = 17.4) PASS; gap +18.8 points, seed floor 5.8
  PHerc0343 45°: rot 16.6 vs ctl 34.0 (half = 17.0) PASS; gap +17.4 points, seed floor 5.8
  PHerc0211 30°: rot 23.2 vs ctl 36.2 (half = 18.1) FAIL; gap +13.0 points, seed floor 6.7
  PHerc0211 45°: rot 27.0 vs ctl 42.5 (half = 21.2) FAIL; gap +15.5 points, seed floor 6.7
P2 tilt no longer matters: rot Bk at 30°/45° <= 2 x own level Bk + 2 points
  PHerc0343 30°: rot 16.1 vs limit 19.4 PASS
  PHerc0343 45°: rot 16.6 vs limit 19.4 PASS
  PHerc0211 30°: rot 23.2 vs limit 24.8 PASS
  PHerc0211 45°: rot 27.0 vs limit 24.8 FAIL
G1 no harm when level: rot W(0) >= 0.8 x ctl W(0), and rot Bk(0) <= ctl Bk(0) + 2 points
  PHerc0343: W rot 28.6 vs 0.8 x ctl 16.6; Bk rot 8.7 vs ctl + 2 = 8.4 FAIL
  PHerc0211: W rot 42.9 vs 0.8 x ctl 22.8; Bk rot 11.4 vs ctl + 2 = 10.1 FAIL
G2 the written face is still read: rot (W - Bk) at 30°/45° >= 0.8 x own level (W - Bk)
  PHerc0343 30°: 21.4 vs 0.8 x 19.9 = 15.9 PASS
  PHerc0343 45°: 27.5 vs 0.8 x 19.9 = 15.9 PASS
  PHerc0211 30°: 31.5 vs 0.8 x 31.5 = 25.2 PASS
  PHerc0211 45°: 31.8 vs 0.8 x 31.5 = 25.2 PASS

VERDICT by the frozen rules: PARTIAL (P1 holds on some comparisons only)
  P2 not all pass; G2 all pass

Against the existing method (PR #2664, read upright = base at 0°): rot at each tilt vs base at 0°
  PHerc0343  base@0°: W 17.8 Bk 3.3 | rot 0°: W 28.6 Bk 8.7 | 15°: W 31.3 Bk 8.4 | 30°: W 37.5 Bk 16.1 | 45°: W 44.1 Bk 16.6
  PHerc0211  base@0°: W 25.3 Bk 4.3 | rot 0°: W 42.9 Bk 11.4 | 15°: W 46.0 Bk 15.8 | 30°: W 54.7 Bk 23.2 | 45°: W 58.8 Bk 27.0

PHerc0211 written face: Pearson r with the winner's reference map, and AUC ink vs blank
  base  0°: r +0.387 auc 0.775 | 15°: r +0.363 auc 0.824 | 30°: r +0.248 auc 0.889 | 45°: r +0.224 auc 0.845
  b43   0°: r +0.403 auc 0.763 | 15°: r +0.361 auc 0.809 | 30°: r +0.261 auc 0.867 | 45°: r +0.208 auc 0.805
  ctl   0°: r +0.350 auc 0.761 | 15°: r +0.313 auc 0.780 | 30°: r +0.206 auc 0.852 | 45°: r +0.190 auc 0.810
  rot   0°: r +0.418 auc 0.797 | 15°: r +0.405 auc 0.822 | 30°: r +0.376 auc 0.862 | 45°: r +0.369 auc 0.855
