rows read 224; expected 64; missing none

PHerc0343  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  17.8 |   3.3 |  28.3 |   7.7 |  45.4 |  26.8 |  50.3 |  26.2 |
| b43 |  16.8 |   4.8 |  27.8 |   9.9 |  43.6 |  21.0 |  48.6 |  27.1 |
| ctl |  19.2 |   5.6 |  33.7 |  15.0 |  52.5 |  36.9 |  53.7 |  36.9 |
| rot |  28.7 |   8.6 |  33.9 |  10.4 |  42.7 |  20.1 |  48.1 |  22.1 |

PHerc0343  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   7.3 |   8.0 |   0.9 |  11.2 |  11.7 |   1.0 |  17.6 |  20.4 |   1.3 |  19.6 |  23.8 |   1.2 |
| b43 |   6.7 |   7.4 |   0.9 |  10.2 |  10.5 |   0.9 |  15.3 |  18.1 |   0.5 |  17.4 |  18.7 |   0.6 |
| ctl |  10.2 |   7.4 |   0.8 |  16.3 |  14.8 |   1.3 |  26.0 |  22.7 |   1.8 |  26.5 |  25.3 |   1.6 |
| rot |  10.8 |  12.7 |   1.3 |  14.4 |  15.1 |   1.5 |  18.3 |  18.9 |   1.4 |  19.6 |  21.4 |   1.2 |

PHerc0211  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  25.3 |   4.3 |  36.8 |  10.8 |  56.5 |  28.5 |  60.8 |  37.3 |
| b43 |  28.5 |   5.8 |  38.3 |  12.7 |  59.0 |  35.2 |  65.4 |  43.0 |
| ctl |  27.5 |   7.1 |  38.8 |  15.5 |  58.0 |  36.6 |  61.2 |  42.1 |
| rot |  42.5 |  11.9 |  49.7 |  16.6 |  58.8 |  27.4 |  63.3 |  30.3 |

PHerc0211  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   1.8 |   8.9 |   0.7 |   3.0 |  16.5 |   1.7 |   6.1 |  29.3 |   2.3 |  10.7 |  31.9 |   2.3 |
| b43 |   1.0 |  10.3 |   0.9 |   3.1 |  17.2 |   2.0 |   6.1 |  29.9 |   2.5 |  19.2 |  33.3 |   1.9 |
| ctl |   3.2 |  10.1 |   1.0 |   5.3 |  18.1 |   2.3 |   9.7 |  30.9 |   2.5 |  13.4 |  31.0 |   2.4 |
| rot |   2.8 |  22.4 |   2.6 |   1.3 |  25.4 |   4.1 |   1.7 |  32.3 |   4.6 |   3.7 |  35.2 |   3.1 |

Seed noise floor: |base (seed 42) - b43 (seed 43)|, points
  PHerc0343  W: 1.0, 0.5, 1.8, 1.7 (max 1.8)   Bk: 1.5, 2.2, 5.8, 0.9 (max 5.8)
  PHerc0211  W: 3.2, 1.5, 2.5, 4.6 (max 4.6)   Bk: 1.5, 1.9, 6.7, 5.7 (max 6.7)

Does ctl still show the failure? (ctl Bk at 30° at least 2 x its level value)
  PHerc0343  ctl Bk 30° 36.9 vs 2 x level 11.2: yes
  PHerc0211  ctl Bk 30° 36.6 vs 2 x level 14.2: yes

P1 false ink when tilted: rot Bk <= half of ctl Bk at 30° and 45°
  PHerc0343 30°: rot 20.1 vs ctl 36.9 (half = 18.4) FAIL; gap +16.8 points, seed floor 5.8
  PHerc0343 45°: rot 22.1 vs ctl 36.9 (half = 18.4) FAIL; gap +14.8 points, seed floor 5.8
  PHerc0211 30°: rot 27.4 vs ctl 36.6 (half = 18.3) FAIL; gap +9.2 points, seed floor 6.7
  PHerc0211 45°: rot 30.3 vs ctl 42.1 (half = 21.1) FAIL; gap +11.8 points, seed floor 6.7
P2 tilt no longer matters: rot Bk at 30°/45° <= 2 x own level Bk + 2 points
  PHerc0343 30°: rot 20.1 vs limit 19.2 FAIL
  PHerc0343 45°: rot 22.1 vs limit 19.2 FAIL
  PHerc0211 30°: rot 27.4 vs limit 25.8 FAIL
  PHerc0211 45°: rot 30.3 vs limit 25.8 FAIL
G1 no harm when level: rot W(0) >= 0.8 x ctl W(0), and rot Bk(0) <= ctl Bk(0) + 2 points
  PHerc0343: W rot 28.7 vs 0.8 x ctl 15.4; Bk rot 8.6 vs ctl + 2 = 7.6 FAIL
  PHerc0211: W rot 42.5 vs 0.8 x ctl 22.0; Bk rot 11.9 vs ctl + 2 = 9.1 FAIL
G2 the written face is still read: rot (W - Bk) at 30°/45° >= 0.8 x own level (W - Bk)
  PHerc0343 30°: 22.6 vs 0.8 x 20.1 = 16.1 PASS
  PHerc0343 45°: 26.0 vs 0.8 x 20.1 = 16.1 PASS
  PHerc0211 30°: 31.4 vs 0.8 x 30.6 = 24.5 PASS
  PHerc0211 45°: 33.0 vs 0.8 x 30.6 = 24.5 PASS

VERDICT by the frozen rules: FAILURE (P1 holds on neither text)
  P2 not all pass; G2 all pass

Against the existing method (PR #2664, read upright = base at 0°): rot at each tilt vs base at 0°
  PHerc0343  base@0°: W 17.8 Bk 3.3 | rot 0°: W 28.7 Bk 8.6 | 15°: W 33.9 Bk 10.4 | 30°: W 42.7 Bk 20.1 | 45°: W 48.1 Bk 22.1
  PHerc0211  base@0°: W 25.3 Bk 4.3 | rot 0°: W 42.5 Bk 11.9 | 15°: W 49.7 Bk 16.6 | 30°: W 58.8 Bk 27.4 | 45°: W 63.3 Bk 30.3

PHerc0211 written face: Pearson r with the winner's reference map, and AUC ink vs blank
  base  0°: r +0.387 auc 0.775 | 15°: r +0.363 auc 0.824 | 30°: r +0.248 auc 0.889 | 45°: r +0.224 auc 0.845
  b43   0°: r +0.403 auc 0.763 | 15°: r +0.361 auc 0.809 | 30°: r +0.261 auc 0.867 | 45°: r +0.208 auc 0.805
  ctl   0°: r +0.345 auc 0.730 | 15°: r +0.309 auc 0.763 | 30°: r +0.214 auc 0.821 | 45°: r +0.187 auc 0.823
  rot   0°: r +0.438 auc 0.828 | 15°: r +0.417 auc 0.866 | 30°: r +0.375 auc 0.900 | 45°: r +0.379 auc 0.900
