rows read 224; expected 64; missing none

PHerc0343  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  17.8 |   3.3 |  28.3 |   7.7 |  45.4 |  26.8 |  50.3 |  26.2 |
| b43 |  16.8 |   4.8 |  27.8 |   9.9 |  43.6 |  21.0 |  48.6 |  27.1 |
| ctl |  18.8 |   7.0 |  29.9 |  13.9 |  47.2 |  38.4 |  51.6 |  36.1 |
| rot |  32.9 |  12.5 |  37.6 |  14.9 |  44.9 |  25.3 |  49.6 |  26.0 |

PHerc0343  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   7.3 |   8.0 |   0.9 |  11.2 |  11.7 |   1.0 |  17.6 |  20.4 |   1.3 |  19.6 |  23.8 |   1.2 |
| b43 |   6.7 |   7.4 |   0.9 |  10.2 |  10.5 |   0.9 |  15.3 |  18.1 |   0.5 |  17.4 |  18.7 |   0.6 |
| ctl |   9.1 |   7.6 |   0.8 |  15.2 |  13.5 |   1.0 |  25.7 |  22.5 |   1.6 |  26.7 |  24.3 |   1.2 |
| rot |  14.6 |  15.7 |   1.9 |  18.4 |  18.2 |   2.6 |  22.9 |  21.3 |   2.4 |  23.3 |  23.9 |   2.2 |

PHerc0211  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  25.3 |   4.3 |  36.8 |  10.8 |  56.5 |  28.5 |  60.8 |  37.3 |
| b43 |  28.5 |   5.8 |  38.3 |  12.7 |  59.0 |  35.2 |  65.4 |  43.0 |
| ctl |  25.5 |   7.7 |  32.6 |  16.9 |  52.9 |  36.5 |  58.8 |  43.0 |
| rot |  47.0 |  18.6 |  52.2 |  23.2 |  62.1 |  35.5 |  65.5 |  40.0 |

PHerc0211  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   1.8 |   8.9 |   0.7 |   3.0 |  16.5 |   1.7 |   6.1 |  29.3 |   2.3 |  10.7 |  31.9 |   2.3 |
| b43 |   1.0 |  10.3 |   0.9 |   3.1 |  17.2 |   2.0 |   6.1 |  29.9 |   2.5 |  19.2 |  33.3 |   1.9 |
| ctl |   1.2 |  10.8 |   0.9 |   1.5 |  14.4 |   1.4 |   1.5 |  26.8 |   1.8 |   3.8 |  29.2 |   1.7 |
| rot |   3.5 |  25.4 |   4.3 |   1.8 |  28.4 |   5.6 |   4.4 |  33.8 |   6.1 |   5.6 |  37.1 |   5.7 |

Seed noise floor: |base (seed 42) - b43 (seed 43)|, points
  PHerc0343  W: 1.0, 0.5, 1.8, 1.7 (max 1.8)   Bk: 1.5, 2.2, 5.8, 0.9 (max 5.8)
  PHerc0211  W: 3.2, 1.5, 2.5, 4.6 (max 4.6)   Bk: 1.5, 1.9, 6.7, 5.7 (max 6.7)

Does ctl still show the failure? (ctl Bk at 30° at least 2 x its level value)
  PHerc0343  ctl Bk 30° 38.4 vs 2 x level 14.0: yes
  PHerc0211  ctl Bk 30° 36.5 vs 2 x level 15.4: yes

P1 false ink when tilted: rot Bk <= half of ctl Bk at 30° and 45°
  PHerc0343 30°: rot 25.3 vs ctl 38.4 (half = 19.2) FAIL; gap +13.1 points, seed floor 5.8
  PHerc0343 45°: rot 26.0 vs ctl 36.1 (half = 18.1) FAIL; gap +10.1 points, seed floor 5.8
  PHerc0211 30°: rot 35.5 vs ctl 36.5 (half = 18.2) FAIL; gap +1.0 points, seed floor 6.7
  PHerc0211 45°: rot 40.0 vs ctl 43.0 (half = 21.5) FAIL; gap +3.0 points, seed floor 6.7
P2 tilt no longer matters: rot Bk at 30°/45° <= 2 x own level Bk + 2 points
  PHerc0343 30°: rot 25.3 vs limit 27.0 PASS
  PHerc0343 45°: rot 26.0 vs limit 27.0 PASS
  PHerc0211 30°: rot 35.5 vs limit 39.2 PASS
  PHerc0211 45°: rot 40.0 vs limit 39.2 FAIL
G1 no harm when level: rot W(0) >= 0.8 x ctl W(0), and rot Bk(0) <= ctl Bk(0) + 2 points
  PHerc0343: W rot 32.9 vs 0.8 x ctl 15.0; Bk rot 12.5 vs ctl + 2 = 9.0 FAIL
  PHerc0211: W rot 47.0 vs 0.8 x ctl 20.4; Bk rot 18.6 vs ctl + 2 = 9.7 FAIL
G2 the written face is still read: rot (W - Bk) at 30°/45° >= 0.8 x own level (W - Bk)
  PHerc0343 30°: 19.6 vs 0.8 x 20.4 = 16.3 PASS
  PHerc0343 45°: 23.6 vs 0.8 x 20.4 = 16.3 PASS
  PHerc0211 30°: 26.6 vs 0.8 x 28.4 = 22.7 PASS
  PHerc0211 45°: 25.5 vs 0.8 x 28.4 = 22.7 PASS

VERDICT by the frozen rules: FAILURE (P1 holds on neither text)
  P2 not all pass; G2 all pass

Against the existing method (PR #2664, read upright = base at 0°): rot at each tilt vs base at 0°
  PHerc0343  base@0°: W 17.8 Bk 3.3 | rot 0°: W 32.9 Bk 12.5 | 15°: W 37.6 Bk 14.9 | 30°: W 44.9 Bk 25.3 | 45°: W 49.6 Bk 26.0
  PHerc0211  base@0°: W 25.3 Bk 4.3 | rot 0°: W 47.0 Bk 18.6 | 15°: W 52.2 Bk 23.2 | 30°: W 62.1 Bk 35.5 | 45°: W 65.5 Bk 40.0

PHerc0211 written face: Pearson r with the winner's reference map, and AUC ink vs blank
  base  0°: r +0.387 auc 0.775 | 15°: r +0.363 auc 0.824 | 30°: r +0.248 auc 0.889 | 45°: r +0.224 auc 0.845
  b43   0°: r +0.403 auc 0.763 | 15°: r +0.361 auc 0.809 | 30°: r +0.261 auc 0.867 | 45°: r +0.208 auc 0.805
  ctl   0°: r +0.353 auc 0.833 | 15°: r +0.303 auc 0.841 | 30°: r +0.218 auc 0.905 | 45°: r +0.195 auc 0.892
  rot   0°: r +0.427 auc 0.847 | 15°: r +0.418 auc 0.886 | 30°: r +0.376 auc 0.915 | 45°: r +0.368 auc 0.902
