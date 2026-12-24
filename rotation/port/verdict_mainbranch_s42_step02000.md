rows read 224; expected 64; missing none

PHerc0343  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  17.8 |   3.3 |  28.3 |   7.7 |  45.4 |  26.8 |  50.3 |  26.2 |
| b43 |  16.8 |   4.8 |  27.8 |   9.9 |  43.6 |  21.0 |  48.6 |  27.1 |
| ctl |  22.9 |   7.7 |  34.0 |  16.0 |  50.5 |  37.8 |  55.1 |  36.9 |
| rot |  31.7 |  11.8 |  35.0 |  11.7 |  41.8 |  20.3 |  47.6 |  20.1 |

PHerc0343  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   7.3 |   8.0 |   0.9 |  11.2 |  11.7 |   1.0 |  17.6 |  20.4 |   1.3 |  19.6 |  23.8 |   1.2 |
| b43 |   6.7 |   7.4 |   0.9 |  10.2 |  10.5 |   0.9 |  15.3 |  18.1 |   0.5 |  17.4 |  18.7 |   0.6 |
| ctl |  11.9 |  10.2 |   1.4 |  19.1 |  15.6 |   1.5 |  29.2 |  24.8 |   1.8 |  30.8 |  27.3 |   1.4 |
| rot |  12.5 |  14.6 |   1.4 |  15.7 |  16.2 |   1.4 |  19.1 |  18.4 |   0.8 |  19.9 |  21.1 |   0.7 |

PHerc0211  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  25.3 |   4.3 |  36.8 |  10.8 |  56.5 |  28.5 |  60.8 |  37.3 |
| b43 |  28.5 |   5.8 |  38.3 |  12.7 |  59.0 |  35.2 |  65.4 |  43.0 |
| ctl |  31.0 |   9.5 |  40.2 |  17.7 |  58.5 |  40.0 |  63.6 |  46.6 |
| rot |  46.5 |  15.2 |  50.9 |  19.0 |  58.3 |  28.4 |  61.9 |  32.4 |

PHerc0211  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   1.8 |   8.9 |   0.7 |   3.0 |  16.5 |   1.7 |   6.1 |  29.3 |   2.3 |  10.7 |  31.9 |   2.3 |
| b43 |   1.0 |  10.3 |   0.9 |   3.1 |  17.2 |   2.0 |   6.1 |  29.9 |   2.5 |  19.2 |  33.3 |   1.9 |
| ctl |   2.1 |  13.3 |   1.1 |   3.9 |  19.6 |   2.0 |   7.9 |  32.5 |   2.5 |  18.8 |  34.8 |   2.0 |
| rot |   3.3 |  25.1 |   3.0 |   3.6 |  27.1 |   3.5 |   2.8 |  32.3 |   3.2 |   3.8 |  35.6 |   2.4 |

Seed noise floor: |base (seed 42) - b43 (seed 43)|, points
  PHerc0343  W: 1.0, 0.5, 1.8, 1.7 (max 1.8)   Bk: 1.5, 2.2, 5.8, 0.9 (max 5.8)
  PHerc0211  W: 3.2, 1.5, 2.5, 4.6 (max 4.6)   Bk: 1.5, 1.9, 6.7, 5.7 (max 6.7)

Does ctl still show the failure? (ctl Bk at 30° at least 2 x its level value)
  PHerc0343  ctl Bk 30° 37.8 vs 2 x level 15.4: yes
  PHerc0211  ctl Bk 30° 40.0 vs 2 x level 19.0: yes

P1 false ink when tilted: rot Bk <= half of ctl Bk at 30° and 45°
  PHerc0343 30°: rot 20.3 vs ctl 37.8 (half = 18.9) FAIL; gap +17.5 points, seed floor 5.8
  PHerc0343 45°: rot 20.1 vs ctl 36.9 (half = 18.4) FAIL; gap +16.8 points, seed floor 5.8
  PHerc0211 30°: rot 28.4 vs ctl 40.0 (half = 20.0) FAIL; gap +11.6 points, seed floor 6.7
  PHerc0211 45°: rot 32.4 vs ctl 46.6 (half = 23.3) FAIL; gap +14.2 points, seed floor 6.7
P2 tilt no longer matters: rot Bk at 30°/45° <= 2 x own level Bk + 2 points
  PHerc0343 30°: rot 20.3 vs limit 25.6 PASS
  PHerc0343 45°: rot 20.1 vs limit 25.6 PASS
  PHerc0211 30°: rot 28.4 vs limit 32.4 PASS
  PHerc0211 45°: rot 32.4 vs limit 32.4 PASS
G1 no harm when level: rot W(0) >= 0.8 x ctl W(0), and rot Bk(0) <= ctl Bk(0) + 2 points
  PHerc0343: W rot 31.7 vs 0.8 x ctl 18.3; Bk rot 11.8 vs ctl + 2 = 9.7 FAIL
  PHerc0211: W rot 46.5 vs 0.8 x ctl 24.8; Bk rot 15.2 vs ctl + 2 = 11.5 FAIL
G2 the written face is still read: rot (W - Bk) at 30°/45° >= 0.8 x own level (W - Bk)
  PHerc0343 30°: 21.5 vs 0.8 x 19.9 = 15.9 PASS
  PHerc0343 45°: 27.5 vs 0.8 x 19.9 = 15.9 PASS
  PHerc0211 30°: 29.9 vs 0.8 x 31.3 = 25.0 PASS
  PHerc0211 45°: 29.5 vs 0.8 x 31.3 = 25.0 PASS

VERDICT by the frozen rules: FAILURE (P1 holds on neither text)
  P2 all pass; G2 all pass

Against the existing method (PR #2664, read upright = base at 0°): rot at each tilt vs base at 0°
  PHerc0343  base@0°: W 17.8 Bk 3.3 | rot 0°: W 31.7 Bk 11.8 | 15°: W 35.0 Bk 11.7 | 30°: W 41.8 Bk 20.3 | 45°: W 47.6 Bk 20.1
  PHerc0211  base@0°: W 25.3 Bk 4.3 | rot 0°: W 46.5 Bk 15.2 | 15°: W 50.9 Bk 19.0 | 30°: W 58.3 Bk 28.4 | 45°: W 61.9 Bk 32.4

PHerc0211 written face: Pearson r with the winner's reference map, and AUC ink vs blank
  base  0°: r +0.387 auc 0.775 | 15°: r +0.363 auc 0.824 | 30°: r +0.248 auc 0.889 | 45°: r +0.224 auc 0.845
  b43   0°: r +0.403 auc 0.763 | 15°: r +0.361 auc 0.809 | 30°: r +0.261 auc 0.867 | 45°: r +0.208 auc 0.805
  ctl   0°: r +0.374 auc 0.800 | 15°: r +0.333 auc 0.808 | 30°: r +0.220 auc 0.867 | 45°: r +0.202 auc 0.811
  rot   0°: r +0.423 auc 0.815 | 15°: r +0.409 auc 0.850 | 30°: r +0.376 auc 0.884 | 45°: r +0.371 auc 0.880
