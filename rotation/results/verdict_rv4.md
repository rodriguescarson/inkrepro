rows read 80; expected 80; missing none

PHerc0343  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  17.8 |   3.3 |  28.3 |   7.7 |  45.4 |  26.8 |  50.3 |  26.2 |
| b43 |  16.8 |   4.8 |  27.8 |   9.9 |  43.6 |  21.0 |  48.6 |  27.1 |
| ctl |  20.2 |   5.7 |  33.3 |  14.0 |  51.4 |  37.0 |  54.0 |  36.0 |
| rot |  25.8 |   5.9 |  30.1 |   5.7 |  34.1 |  12.3 |  39.1 |  14.1 |
| rv4 |  26.7 |   2.1 |  30.4 |   4.4 |  40.2 |  12.4 |  45.0 |  15.7 |

PHerc0343  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   7.3 |   8.0 |   0.9 |  11.2 |  11.7 |   1.0 |  17.6 |  20.4 |   1.3 |  19.6 |  23.8 |   1.2 |
| b43 |   6.7 |   7.4 |   0.9 |  10.2 |  10.5 |   0.9 |  15.3 |  18.1 |   0.5 |  17.4 |  18.7 |   0.6 |
| ctl |  10.5 |   8.5 |   0.9 |  16.8 |  15.1 |   1.4 |  26.2 |  24.2 |   1.7 |  26.0 |  27.1 |   1.5 |
| rot |   8.3 |  11.6 |   1.3 |  10.5 |  13.8 |   1.2 |  12.7 |  15.5 |   0.9 |  14.0 |  17.2 |   1.0 |
| rv4 |   3.6 |  10.2 |   3.6 |   3.9 |  10.9 |   3.5 |   5.8 |  11.5 |   2.4 |   7.7 |  11.0 |   1.6 |

PHerc0211  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  25.3 |   4.3 |  36.8 |  10.8 |  56.5 |  28.5 |  60.8 |  37.3 |
| b43 |  28.5 |   5.8 |  38.3 |  12.7 |  59.0 |  35.2 |  65.4 |  43.0 |
| ctl |  30.8 |   8.9 |  39.0 |  17.1 |  58.6 |  39.4 |  62.7 |  43.6 |
| rot |  38.1 |   9.0 |  41.7 |  12.9 |  49.9 |  18.5 |  54.3 |  23.2 |
| rv4 |  28.0 |   3.1 |  33.3 |   3.4 |  43.7 |   6.5 |  49.9 |   7.5 |

PHerc0211  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   1.8 |   8.9 |   0.7 |   3.0 |  16.5 |   1.7 |   6.1 |  29.3 |   2.3 |  10.7 |  31.9 |   2.3 |
| b43 |   1.0 |  10.3 |   0.9 |   3.1 |  17.2 |   2.0 |   6.1 |  29.9 |   2.5 |  19.2 |  33.3 |   1.9 |
| ctl |   3.7 |  13.3 |   0.9 |   4.7 |  19.1 |   2.1 |   7.8 |  31.6 |   2.4 |  17.1 |  33.7 |   2.4 |
| rot |   0.5 |  19.7 |   2.5 |   1.0 |  21.7 |   3.1 |   1.9 |  26.9 |   3.3 |   0.5 |  30.1 |   2.8 |
| rv4 |   0.0 |   8.6 |   2.6 |   0.0 |  10.0 |   2.9 |   0.0 |  11.3 |   2.7 |   0.0 |  10.5 |   1.9 |

Seed noise floor: |base (seed 42) - b43 (seed 43)|, points
  PHerc0343  W: 1.0, 0.5, 1.8, 1.7 (max 1.8)   Bk: 1.5, 2.2, 5.8, 0.9 (max 5.8)
  PHerc0211  W: 3.2, 1.5, 2.5, 4.6 (max 4.6)   Bk: 1.5, 1.9, 6.7, 5.7 (max 6.7)

Does ctl still show the failure? (ctl Bk at 30° at least 2 x its level value)
  PHerc0343  ctl Bk 30° 37.0 vs 2 x level 11.4: yes
  PHerc0211  ctl Bk 30° 39.4 vs 2 x level 17.8: yes

P1 false ink when tilted: rot Bk <= half of ctl Bk at 30° and 45°
  PHerc0343 30°: rot 12.3 vs ctl 37.0 (half = 18.5) PASS; gap +24.7 points, seed floor 5.8
  PHerc0343 45°: rot 14.1 vs ctl 36.0 (half = 18.0) PASS; gap +21.9 points, seed floor 5.8
  PHerc0211 30°: rot 18.5 vs ctl 39.4 (half = 19.7) PASS; gap +20.9 points, seed floor 6.7
  PHerc0211 45°: rot 23.2 vs ctl 43.6 (half = 21.8) FAIL; gap +20.4 points, seed floor 6.7
P2 tilt no longer matters: rot Bk at 30°/45° <= 2 x own level Bk + 2 points
  PHerc0343 30°: rot 12.3 vs limit 13.8 PASS
  PHerc0343 45°: rot 14.1 vs limit 13.8 FAIL
  PHerc0211 30°: rot 18.5 vs limit 20.0 PASS
  PHerc0211 45°: rot 23.2 vs limit 20.0 FAIL
G1 no harm when level: rot W(0) >= 0.8 x ctl W(0), and rot Bk(0) <= ctl Bk(0) + 2 points
  PHerc0343: W rot 25.8 vs 0.8 x ctl 16.2; Bk rot 5.9 vs ctl + 2 = 7.7 PASS
  PHerc0211: W rot 38.1 vs 0.8 x ctl 24.6; Bk rot 9.0 vs ctl + 2 = 10.9 PASS
G2 the written face is still read: rot (W - Bk) at 30°/45° >= 0.8 x own level (W - Bk)
  PHerc0343 30°: 21.8 vs 0.8 x 19.9 = 15.9 PASS
  PHerc0343 45°: 25.0 vs 0.8 x 19.9 = 15.9 PASS
  PHerc0211 30°: 31.4 vs 0.8 x 29.1 = 23.3 PASS
  PHerc0211 45°: 31.1 vs 0.8 x 29.1 = 23.3 PASS

VERDICT by the frozen rules: PARTIAL (P1 holds on some comparisons only)
  P2 not all pass; G2 all pass

Against the existing method (PR #2664, read upright = base at 0°): rot at each tilt vs base at 0°
  PHerc0343  base@0°: W 17.8 Bk 3.3 | rot 0°: W 25.8 Bk 5.9 | 15°: W 30.1 Bk 5.7 | 30°: W 34.1 Bk 12.3 | 45°: W 39.1 Bk 14.1
  PHerc0211  base@0°: W 25.3 Bk 4.3 | rot 0°: W 38.1 Bk 9.0 | 15°: W 41.7 Bk 12.9 | 30°: W 49.9 Bk 18.5 | 45°: W 54.3 Bk 23.2

PHerc0211 written face: Pearson r with the winner's reference map, and AUC ink vs blank
  base  0°: r +0.387 auc 0.775 | 15°: r +0.363 auc 0.824 | 30°: r +0.248 auc 0.889 | 45°: r +0.224 auc 0.845
  b43   0°: r +0.403 auc 0.763 | 15°: r +0.361 auc 0.809 | 30°: r +0.261 auc 0.867 | 45°: r +0.208 auc 0.805
  ctl   0°: r +0.372 auc 0.749 | 15°: r +0.321 auc 0.777 | 30°: r +0.218 auc 0.856 | 45°: r +0.188 auc 0.798
  rot   0°: r +0.410 auc 0.814 | 15°: r +0.377 auc 0.837 | 30°: r +0.369 auc 0.863 | 45°: r +0.373 auc 0.884
  rv4   0°: r +0.670 auc 0.930 | 15°: r +0.665 auc 0.952 | 30°: r +0.595 auc 0.963 | 45°: r +0.491 auc 0.962
