rows read 224; expected 64; missing none

PHerc0343  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  17.8 |   3.3 |  28.3 |   7.7 |  45.4 |  26.8 |  50.3 |  26.2 |
| b43 |  16.8 |   4.8 |  27.8 |   9.9 |  43.6 |  21.0 |  48.6 |  27.1 |
| ctl |  21.5 |   6.7 |  33.1 |  14.7 |  53.0 |  37.7 |  55.8 |  39.8 |
| rot |  27.8 |   7.9 |  32.7 |   7.9 |  37.5 |  14.5 |  41.0 |  15.6 |

PHerc0343  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   7.3 |   8.0 |   0.9 |  11.2 |  11.7 |   1.0 |  17.6 |  20.4 |   1.3 |  19.6 |  23.8 |   1.2 |
| b43 |   6.7 |   7.4 |   0.9 |  10.2 |  10.5 |   0.9 |  15.3 |  18.1 |   0.5 |  17.4 |  18.7 |   0.6 |
| ctl |  10.3 |   9.2 |   1.1 |  16.8 |  15.4 |   1.5 |  27.5 |  25.2 |   2.0 |  28.2 |  29.6 |   1.7 |
| rot |   9.8 |  11.4 |   1.3 |  12.9 |  15.2 |   1.5 |  16.0 |  17.1 |   1.1 |  16.4 |  18.9 |   0.9 |

PHerc0211  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  25.3 |   4.3 |  36.8 |  10.8 |  56.5 |  28.5 |  60.8 |  37.3 |
| b43 |  28.5 |   5.8 |  38.3 |  12.7 |  59.0 |  35.2 |  65.4 |  43.0 |
| ctl |  30.2 |   8.7 |  37.9 |  18.1 |  59.5 |  41.9 |  64.5 |  45.5 |
| rot |  39.4 |   9.4 |  43.8 |  13.5 |  53.9 |  20.3 |  57.0 |  25.6 |

PHerc0211  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   1.8 |   8.9 |   0.7 |   3.0 |  16.5 |   1.7 |   6.1 |  29.3 |   2.3 |  10.7 |  31.9 |   2.3 |
| b43 |   1.0 |  10.3 |   0.9 |   3.1 |  17.2 |   2.0 |   6.1 |  29.9 |   2.5 |  19.2 |  33.3 |   1.9 |
| ctl |   2.5 |  13.0 |   1.2 |   3.3 |  18.1 |   2.1 |   6.7 |  32.5 |   2.8 |  11.9 |  36.7 |   2.6 |
| rot |   5.0 |  21.1 |   2.4 |   2.5 |  23.3 |   3.2 |   5.0 |  29.0 |   3.3 |   7.6 |  31.2 |   2.6 |

Seed noise floor: |base (seed 42) - b43 (seed 43)|, points
  PHerc0343  W: 1.0, 0.5, 1.8, 1.7 (max 1.8)   Bk: 1.5, 2.2, 5.8, 0.9 (max 5.8)
  PHerc0211  W: 3.2, 1.5, 2.5, 4.6 (max 4.6)   Bk: 1.5, 1.9, 6.7, 5.7 (max 6.7)

Does ctl still show the failure? (ctl Bk at 30° at least 2 x its level value)
  PHerc0343  ctl Bk 30° 37.7 vs 2 x level 13.4: yes
  PHerc0211  ctl Bk 30° 41.9 vs 2 x level 17.4: yes

P1 false ink when tilted: rot Bk <= half of ctl Bk at 30° and 45°
  PHerc0343 30°: rot 14.5 vs ctl 37.7 (half = 18.9) PASS; gap +23.2 points, seed floor 5.8
  PHerc0343 45°: rot 15.6 vs ctl 39.8 (half = 19.9) PASS; gap +24.2 points, seed floor 5.8
  PHerc0211 30°: rot 20.3 vs ctl 41.9 (half = 20.9) PASS; gap +21.6 points, seed floor 6.7
  PHerc0211 45°: rot 25.6 vs ctl 45.5 (half = 22.8) FAIL; gap +19.9 points, seed floor 6.7
P2 tilt no longer matters: rot Bk at 30°/45° <= 2 x own level Bk + 2 points
  PHerc0343 30°: rot 14.5 vs limit 17.8 PASS
  PHerc0343 45°: rot 15.6 vs limit 17.8 PASS
  PHerc0211 30°: rot 20.3 vs limit 20.8 PASS
  PHerc0211 45°: rot 25.6 vs limit 20.8 FAIL
G1 no harm when level: rot W(0) >= 0.8 x ctl W(0), and rot Bk(0) <= ctl Bk(0) + 2 points
  PHerc0343: W rot 27.8 vs 0.8 x ctl 17.2; Bk rot 7.9 vs ctl + 2 = 8.7 PASS
  PHerc0211: W rot 39.4 vs 0.8 x ctl 24.2; Bk rot 9.4 vs ctl + 2 = 10.7 PASS
G2 the written face is still read: rot (W - Bk) at 30°/45° >= 0.8 x own level (W - Bk)
  PHerc0343 30°: 23.0 vs 0.8 x 19.9 = 15.9 PASS
  PHerc0343 45°: 25.4 vs 0.8 x 19.9 = 15.9 PASS
  PHerc0211 30°: 33.6 vs 0.8 x 30.0 = 24.0 PASS
  PHerc0211 45°: 31.4 vs 0.8 x 30.0 = 24.0 PASS

VERDICT by the frozen rules: PARTIAL (P1 holds on some comparisons only)
  P2 not all pass; G2 all pass

Against the existing method (PR #2664, read upright = base at 0°): rot at each tilt vs base at 0°
  PHerc0343  base@0°: W 17.8 Bk 3.3 | rot 0°: W 27.8 Bk 7.9 | 15°: W 32.7 Bk 7.9 | 30°: W 37.5 Bk 14.5 | 45°: W 41.0 Bk 15.6
  PHerc0211  base@0°: W 25.3 Bk 4.3 | rot 0°: W 39.4 Bk 9.4 | 15°: W 43.8 Bk 13.5 | 30°: W 53.9 Bk 20.3 | 45°: W 57.0 Bk 25.6

PHerc0211 written face: Pearson r with the winner's reference map, and AUC ink vs blank
  base  0°: r +0.387 auc 0.775 | 15°: r +0.363 auc 0.824 | 30°: r +0.248 auc 0.889 | 45°: r +0.224 auc 0.845
  b43   0°: r +0.403 auc 0.763 | 15°: r +0.361 auc 0.809 | 30°: r +0.261 auc 0.867 | 45°: r +0.208 auc 0.805
  ctl   0°: r +0.368 auc 0.812 | 15°: r +0.328 auc 0.787 | 30°: r +0.232 auc 0.868 | 45°: r +0.202 auc 0.853
  rot   0°: r +0.400 auc 0.757 | 15°: r +0.390 auc 0.799 | 30°: r +0.380 auc 0.832 | 45°: r +0.372 auc 0.834
