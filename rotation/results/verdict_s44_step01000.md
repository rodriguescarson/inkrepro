rows read 224; expected 64; missing none

PHerc0343  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  17.8 |   3.3 |  28.3 |   7.7 |  45.4 |  26.8 |  50.3 |  26.2 |
| b43 |  16.8 |   4.8 |  27.8 |   9.9 |  43.6 |  21.0 |  48.6 |  27.1 |
| ctl |  22.1 |   6.5 |  36.7 |  16.5 |  56.0 |  39.9 |  58.4 |  42.0 |
| rot |  25.2 |   6.9 |  30.6 |   7.3 |  38.3 |  13.2 |  42.4 |  16.2 |

PHerc0343  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   7.3 |   8.0 |   0.9 |  11.2 |  11.7 |   1.0 |  17.6 |  20.4 |   1.3 |  19.6 |  23.8 |   1.2 |
| b43 |   6.7 |   7.4 |   0.9 |  10.2 |  10.5 |   0.9 |  15.3 |  18.1 |   0.5 |  17.4 |  18.7 |   0.6 |
| ctl |  10.0 |   9.4 |   1.3 |  17.6 |  16.2 |   1.7 |  30.2 |  28.3 |   2.5 |  29.7 |  31.1 |   2.3 |
| rot |   8.0 |   9.9 |   0.9 |  10.5 |  13.1 |   1.0 |  13.5 |  16.3 |   0.8 |  14.4 |  18.4 |   0.6 |

PHerc0211  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  25.3 |   4.3 |  36.8 |  10.8 |  56.5 |  28.5 |  60.8 |  37.3 |
| b43 |  28.5 |   5.8 |  38.3 |  12.7 |  59.0 |  35.2 |  65.4 |  43.0 |
| ctl |  29.5 |   9.4 |  40.8 |  18.9 |  63.0 |  43.5 |  66.7 |  48.1 |
| rot |  37.7 |   9.1 |  41.8 |  13.2 |  54.6 |  20.5 |  58.3 |  25.2 |

PHerc0211  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   1.8 |   8.9 |   0.7 |   3.0 |  16.5 |   1.7 |   6.1 |  29.3 |   2.3 |  10.7 |  31.9 |   2.3 |
| b43 |   1.0 |  10.3 |   0.9 |   3.1 |  17.2 |   2.0 |   6.1 |  29.9 |   2.5 |  19.2 |  33.3 |   1.9 |
| ctl |   2.1 |  12.8 |   1.5 |   1.3 |  19.4 |   2.4 |   5.8 |  35.5 |   3.6 |   8.2 |  37.0 |   3.0 |
| rot |   1.7 |  17.9 |   1.1 |   0.7 |  20.4 |   2.0 |   3.1 |  28.7 |   2.3 |   6.1 |  32.1 |   1.8 |

Seed noise floor: |base (seed 42) - b43 (seed 43)|, points
  PHerc0343  W: 1.0, 0.5, 1.8, 1.7 (max 1.8)   Bk: 1.5, 2.2, 5.8, 0.9 (max 5.8)
  PHerc0211  W: 3.2, 1.5, 2.5, 4.6 (max 4.6)   Bk: 1.5, 1.9, 6.7, 5.7 (max 6.7)

Does ctl still show the failure? (ctl Bk at 30° at least 2 x its level value)
  PHerc0343  ctl Bk 30° 39.9 vs 2 x level 13.0: yes
  PHerc0211  ctl Bk 30° 43.5 vs 2 x level 18.8: yes

P1 false ink when tilted: rot Bk <= half of ctl Bk at 30° and 45°
  PHerc0343 30°: rot 13.2 vs ctl 39.9 (half = 20.0) PASS; gap +26.7 points, seed floor 5.8
  PHerc0343 45°: rot 16.2 vs ctl 42.0 (half = 21.0) PASS; gap +25.8 points, seed floor 5.8
  PHerc0211 30°: rot 20.5 vs ctl 43.5 (half = 21.8) PASS; gap +23.0 points, seed floor 6.7
  PHerc0211 45°: rot 25.2 vs ctl 48.1 (half = 24.1) FAIL; gap +22.9 points, seed floor 6.7
P2 tilt no longer matters: rot Bk at 30°/45° <= 2 x own level Bk + 2 points
  PHerc0343 30°: rot 13.2 vs limit 15.8 PASS
  PHerc0343 45°: rot 16.2 vs limit 15.8 FAIL
  PHerc0211 30°: rot 20.5 vs limit 20.2 FAIL
  PHerc0211 45°: rot 25.2 vs limit 20.2 FAIL
G1 no harm when level: rot W(0) >= 0.8 x ctl W(0), and rot Bk(0) <= ctl Bk(0) + 2 points
  PHerc0343: W rot 25.2 vs 0.8 x ctl 17.7; Bk rot 6.9 vs ctl + 2 = 8.5 PASS
  PHerc0211: W rot 37.7 vs 0.8 x ctl 23.6; Bk rot 9.1 vs ctl + 2 = 11.4 PASS
G2 the written face is still read: rot (W - Bk) at 30°/45° >= 0.8 x own level (W - Bk)
  PHerc0343 30°: 25.1 vs 0.8 x 18.3 = 14.6 PASS
  PHerc0343 45°: 26.2 vs 0.8 x 18.3 = 14.6 PASS
  PHerc0211 30°: 34.1 vs 0.8 x 28.6 = 22.9 PASS
  PHerc0211 45°: 33.1 vs 0.8 x 28.6 = 22.9 PASS

VERDICT by the frozen rules: PARTIAL (P1 holds on some comparisons only)
  P2 not all pass; G2 all pass

Against the existing method (PR #2664, read upright = base at 0°): rot at each tilt vs base at 0°
  PHerc0343  base@0°: W 17.8 Bk 3.3 | rot 0°: W 25.2 Bk 6.9 | 15°: W 30.6 Bk 7.3 | 30°: W 38.3 Bk 13.2 | 45°: W 42.4 Bk 16.2
  PHerc0211  base@0°: W 25.3 Bk 4.3 | rot 0°: W 37.7 Bk 9.1 | 15°: W 41.8 Bk 13.2 | 30°: W 54.6 Bk 20.5 | 45°: W 58.3 Bk 25.2

PHerc0211 written face: Pearson r with the winner's reference map, and AUC ink vs blank
  base  0°: r +0.387 auc 0.775 | 15°: r +0.363 auc 0.824 | 30°: r +0.248 auc 0.889 | 45°: r +0.224 auc 0.845
  b43   0°: r +0.403 auc 0.763 | 15°: r +0.361 auc 0.809 | 30°: r +0.261 auc 0.867 | 45°: r +0.208 auc 0.805
  ctl   0°: r +0.359 auc 0.821 | 15°: r +0.343 auc 0.831 | 30°: r +0.237 auc 0.891 | 45°: r +0.190 auc 0.878
  rot   0°: r +0.434 auc 0.812 | 15°: r +0.404 auc 0.855 | 30°: r +0.397 auc 0.893 | 45°: r +0.369 auc 0.864
