rows read 160; expected 64; missing none

PHerc0343  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  17.8 |   3.3 |  28.3 |   7.7 |  45.4 |  26.8 |  50.3 |  26.2 |
| b43 |  16.8 |   4.8 |  27.8 |   9.9 |  43.6 |  21.0 |  48.6 |  27.1 |
| ctl |  25.8 |   7.9 |  40.6 |  17.2 |  58.4 |  39.8 |  58.7 |  38.9 |
| rot |  28.9 |   6.9 |  32.4 |   7.2 |  37.9 |  13.6 |  40.0 |  15.7 |

PHerc0343  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   7.3 |   8.0 |   0.9 |  11.2 |  11.7 |   1.0 |  17.6 |  20.4 |   1.3 |  19.6 |  23.8 |   1.2 |
| b43 |   6.7 |   7.4 |   0.9 |  10.2 |  10.5 |   0.9 |  15.3 |  18.1 |   0.5 |  17.4 |  18.7 |   0.6 |
| ctl |  13.8 |  11.6 |   1.8 |  21.9 |  20.2 |   2.4 |  31.8 |  30.3 |   3.0 |  31.5 |  33.0 |   2.7 |
| rot |   8.2 |  12.1 |   0.9 |  11.1 |  14.2 |   0.8 |  14.1 |  16.1 |   0.6 |  15.1 |  17.3 |   0.5 |

PHerc0211  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  25.3 |   4.3 |  36.8 |  10.8 |  56.5 |  28.5 |  60.8 |  37.3 |
| b43 |  28.5 |   5.8 |  38.3 |  12.7 |  59.0 |  35.2 |  65.4 |  43.0 |
| ctl |  39.4 |  12.2 |  49.6 |  22.5 |  66.0 |  44.6 |  69.6 |  50.3 |
| rot |  40.7 |   7.8 |  43.4 |  11.6 |  52.2 |  15.9 |  54.2 |  20.1 |

PHerc0211  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   1.8 |   8.9 |   0.7 |   3.0 |  16.5 |   1.7 |   6.1 |  29.3 |   2.3 |  10.7 |  31.9 |   2.3 |
| b43 |   1.0 |  10.3 |   0.9 |   3.1 |  17.2 |   2.0 |   6.1 |  29.9 |   2.5 |  19.2 |  33.3 |   1.9 |
| ctl |   2.3 |  19.1 |   2.1 |   6.2 |  26.9 |   3.7 |   7.5 |  39.3 |   4.1 |  21.5 |  41.6 |   3.5 |
| rot |   4.3 |  20.0 |   1.7 |   0.4 |  22.4 |   2.4 |   1.2 |  27.1 |   1.9 |   0.9 |  27.1 |   1.3 |

Seed noise floor: |base (seed 42) - b43 (seed 43)|, points
  PHerc0343  W: 1.0, 0.5, 1.8, 1.7 (max 1.8)   Bk: 1.5, 2.2, 5.8, 0.9 (max 5.8)
  PHerc0211  W: 3.2, 1.5, 2.5, 4.6 (max 4.6)   Bk: 1.5, 1.9, 6.7, 5.7 (max 6.7)

Does ctl still show the failure? (ctl Bk at 30° at least 2 x its level value)
  PHerc0343  ctl Bk 30° 39.8 vs 2 x level 15.8: yes
  PHerc0211  ctl Bk 30° 44.6 vs 2 x level 24.4: yes

P1 false ink when tilted: rot Bk <= half of ctl Bk at 30° and 45°
  PHerc0343 30°: rot 13.6 vs ctl 39.8 (half = 19.9) PASS; gap +26.2 points, seed floor 5.8
  PHerc0343 45°: rot 15.7 vs ctl 38.9 (half = 19.4) PASS; gap +23.2 points, seed floor 5.8
  PHerc0211 30°: rot 15.9 vs ctl 44.6 (half = 22.3) PASS; gap +28.7 points, seed floor 6.7
  PHerc0211 45°: rot 20.1 vs ctl 50.3 (half = 25.1) PASS; gap +30.2 points, seed floor 6.7
P2 tilt no longer matters: rot Bk at 30°/45° <= 2 x own level Bk + 2 points
  PHerc0343 30°: rot 13.6 vs limit 15.8 PASS
  PHerc0343 45°: rot 15.7 vs limit 15.8 PASS
  PHerc0211 30°: rot 15.9 vs limit 17.6 PASS
  PHerc0211 45°: rot 20.1 vs limit 17.6 FAIL
G1 no harm when level: rot W(0) >= 0.8 x ctl W(0), and rot Bk(0) <= ctl Bk(0) + 2 points
  PHerc0343: W rot 28.9 vs 0.8 x ctl 20.6; Bk rot 6.9 vs ctl + 2 = 9.9 PASS
  PHerc0211: W rot 40.7 vs 0.8 x ctl 31.5; Bk rot 7.8 vs ctl + 2 = 14.2 PASS
G2 the written face is still read: rot (W - Bk) at 30°/45° >= 0.8 x own level (W - Bk)
  PHerc0343 30°: 24.3 vs 0.8 x 22.0 = 17.6 PASS
  PHerc0343 45°: 24.3 vs 0.8 x 22.0 = 17.6 PASS
  PHerc0211 30°: 36.3 vs 0.8 x 32.9 = 26.3 PASS
  PHerc0211 45°: 34.1 vs 0.8 x 32.9 = 26.3 PASS

VERDICT by the frozen rules: SUCCESS (P1 and G1 hold)
  P2 not all pass; G2 all pass

Against the existing method (PR #2664, read upright = base at 0°): rot at each tilt vs base at 0°
  PHerc0343  base@0°: W 17.8 Bk 3.3 | rot 0°: W 28.9 Bk 6.9 | 15°: W 32.4 Bk 7.2 | 30°: W 37.9 Bk 13.6 | 45°: W 40.0 Bk 15.7
  PHerc0211  base@0°: W 25.3 Bk 4.3 | rot 0°: W 40.7 Bk 7.8 | 15°: W 43.4 Bk 11.6 | 30°: W 52.2 Bk 15.9 | 45°: W 54.2 Bk 20.1

PHerc0211 written face: Pearson r with the winner's reference map, and AUC ink vs blank
  base  0°: r +0.387 auc 0.775 | 15°: r +0.363 auc 0.824 | 30°: r +0.248 auc 0.889 | 45°: r +0.224 auc 0.845
  b43   0°: r +0.403 auc 0.763 | 15°: r +0.361 auc 0.809 | 30°: r +0.261 auc 0.867 | 45°: r +0.208 auc 0.805
  ctl   0°: r +0.392 auc 0.827 | 15°: r +0.329 auc 0.830 | 30°: r +0.228 auc 0.886 | 45°: r +0.210 auc 0.823
  rot   0°: r +0.453 auc 0.850 | 15°: r +0.430 auc 0.882 | 30°: r +0.414 auc 0.929 | 45°: r +0.410 auc 0.910
