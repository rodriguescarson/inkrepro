rows read 224; expected 64; missing none

PHerc0343  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  17.8 |   3.3 |  28.3 |   7.7 |  45.4 |  26.8 |  50.3 |  26.2 |
| b43 |  16.8 |   4.8 |  27.8 |   9.9 |  43.6 |  21.0 |  48.6 |  27.1 |
| ctl |  20.2 |   7.5 |  31.7 |  15.9 |  49.1 |  34.0 |  53.4 |  35.1 |
| rot |  32.8 |  10.7 |  36.1 |  12.4 |  42.6 |  19.6 |  46.9 |  20.5 |

PHerc0343  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   7.3 |   8.0 |   0.9 |  11.2 |  11.7 |   1.0 |  17.6 |  20.4 |   1.3 |  19.6 |  23.8 |   1.2 |
| b43 |   6.7 |   7.4 |   0.9 |  10.2 |  10.5 |   0.9 |  15.3 |  18.1 |   0.5 |  17.4 |  18.7 |   0.6 |
| ctl |  11.1 |   8.2 |   1.1 |  18.1 |  14.7 |   1.6 |  27.9 |  23.1 |   1.5 |  28.7 |  27.0 |   1.6 |
| rot |  13.3 |  14.5 |   1.7 |  16.4 |  17.7 |   1.8 |  18.3 |  18.7 |   1.3 |  18.6 |  22.2 |   1.3 |

PHerc0211  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  25.3 |   4.3 |  36.8 |  10.8 |  56.5 |  28.5 |  60.8 |  37.3 |
| b43 |  28.5 |   5.8 |  38.3 |  12.7 |  59.0 |  35.2 |  65.4 |  43.0 |
| ctl |  31.1 |   8.6 |  39.1 |  16.7 |  55.6 |  38.7 |  59.4 |  40.0 |
| rot |  45.5 |  13.1 |  51.1 |  17.9 |  58.1 |  25.7 |  60.0 |  28.8 |

PHerc0211  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   1.8 |   8.9 |   0.7 |   3.0 |  16.5 |   1.7 |   6.1 |  29.3 |   2.3 |  10.7 |  31.9 |   2.3 |
| b43 |   1.0 |  10.3 |   0.9 |   3.1 |  17.2 |   2.0 |   6.1 |  29.9 |   2.5 |  19.2 |  33.3 |   1.9 |
| ctl |   4.7 |  13.6 |   1.4 |   4.4 |  19.0 |   2.2 |   7.9 |  30.9 |   2.7 |   9.8 |  31.6 |   2.2 |
| rot |   3.3 |  25.8 |   4.3 |   2.6 |  27.9 |   5.0 |   3.8 |  32.8 |   4.6 |   5.5 |  33.9 |   3.7 |

Seed noise floor: |base (seed 42) - b43 (seed 43)|, points
  PHerc0343  W: 1.0, 0.5, 1.8, 1.7 (max 1.8)   Bk: 1.5, 2.2, 5.8, 0.9 (max 5.8)
  PHerc0211  W: 3.2, 1.5, 2.5, 4.6 (max 4.6)   Bk: 1.5, 1.9, 6.7, 5.7 (max 6.7)

Does ctl still show the failure? (ctl Bk at 30° at least 2 x its level value)
  PHerc0343  ctl Bk 30° 34.0 vs 2 x level 15.0: yes
  PHerc0211  ctl Bk 30° 38.7 vs 2 x level 17.2: yes

P1 false ink when tilted: rot Bk <= half of ctl Bk at 30° and 45°
  PHerc0343 30°: rot 19.6 vs ctl 34.0 (half = 17.0) FAIL; gap +14.4 points, seed floor 5.8
  PHerc0343 45°: rot 20.5 vs ctl 35.1 (half = 17.5) FAIL; gap +14.6 points, seed floor 5.8
  PHerc0211 30°: rot 25.7 vs ctl 38.7 (half = 19.4) FAIL; gap +13.0 points, seed floor 6.7
  PHerc0211 45°: rot 28.8 vs ctl 40.0 (half = 20.0) FAIL; gap +11.2 points, seed floor 6.7
P2 tilt no longer matters: rot Bk at 30°/45° <= 2 x own level Bk + 2 points
  PHerc0343 30°: rot 19.6 vs limit 23.4 PASS
  PHerc0343 45°: rot 20.5 vs limit 23.4 PASS
  PHerc0211 30°: rot 25.7 vs limit 28.2 PASS
  PHerc0211 45°: rot 28.8 vs limit 28.2 FAIL
G1 no harm when level: rot W(0) >= 0.8 x ctl W(0), and rot Bk(0) <= ctl Bk(0) + 2 points
  PHerc0343: W rot 32.8 vs 0.8 x ctl 16.2; Bk rot 10.7 vs ctl + 2 = 9.5 FAIL
  PHerc0211: W rot 45.5 vs 0.8 x ctl 24.9; Bk rot 13.1 vs ctl + 2 = 10.6 FAIL
G2 the written face is still read: rot (W - Bk) at 30°/45° >= 0.8 x own level (W - Bk)
  PHerc0343 30°: 23.0 vs 0.8 x 22.1 = 17.7 PASS
  PHerc0343 45°: 26.4 vs 0.8 x 22.1 = 17.7 PASS
  PHerc0211 30°: 32.4 vs 0.8 x 32.4 = 25.9 PASS
  PHerc0211 45°: 31.2 vs 0.8 x 32.4 = 25.9 PASS

VERDICT by the frozen rules: FAILURE (P1 holds on neither text)
  P2 not all pass; G2 all pass

Against the existing method (PR #2664, read upright = base at 0°): rot at each tilt vs base at 0°
  PHerc0343  base@0°: W 17.8 Bk 3.3 | rot 0°: W 32.8 Bk 10.7 | 15°: W 36.1 Bk 12.4 | 30°: W 42.6 Bk 19.6 | 45°: W 46.9 Bk 20.5
  PHerc0211  base@0°: W 25.3 Bk 4.3 | rot 0°: W 45.5 Bk 13.1 | 15°: W 51.1 Bk 17.9 | 30°: W 58.1 Bk 25.7 | 45°: W 60.0 Bk 28.8

PHerc0211 written face: Pearson r with the winner's reference map, and AUC ink vs blank
  base  0°: r +0.387 auc 0.775 | 15°: r +0.363 auc 0.824 | 30°: r +0.248 auc 0.889 | 45°: r +0.224 auc 0.845
  b43   0°: r +0.403 auc 0.763 | 15°: r +0.361 auc 0.809 | 30°: r +0.261 auc 0.867 | 45°: r +0.208 auc 0.805
  ctl   0°: r +0.355 auc 0.752 | 15°: r +0.325 auc 0.756 | 30°: r +0.211 auc 0.834 | 45°: r +0.199 auc 0.849
  rot   0°: r +0.409 auc 0.821 | 15°: r +0.406 auc 0.848 | 30°: r +0.374 auc 0.864 | 45°: r +0.366 auc 0.870
