rows read 224; expected 64; missing none

PHerc0343  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  17.8 |   3.3 |  28.3 |   7.7 |  45.4 |  26.8 |  50.3 |  26.2 |
| b43 |  16.8 |   4.8 |  27.8 |   9.9 |  43.6 |  21.0 |  48.6 |  27.1 |
| ctl |  13.1 |   3.5 |  22.7 |   7.8 |  41.7 |  24.7 |  45.6 |  27.0 |
| rot |  28.1 |   7.5 |  33.5 |   7.6 |  41.4 |  15.5 |  43.6 |  15.1 |

PHerc0343  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   7.3 |   8.0 |   0.9 |  11.2 |  11.7 |   1.0 |  17.6 |  20.4 |   1.3 |  19.6 |  23.8 |   1.2 |
| b43 |   6.7 |   7.4 |   0.9 |  10.2 |  10.5 |   0.9 |  15.3 |  18.1 |   0.5 |  17.4 |  18.7 |   0.6 |
| ctl |   5.6 |   4.6 |   0.3 |  10.4 |   7.9 |   0.4 |  19.2 |  16.5 |   0.8 |  19.9 |  18.8 |   0.7 |
| rot |  10.4 |  12.2 |   1.6 |  14.2 |  15.6 |   1.8 |  16.6 |  17.9 |   1.4 |  17.6 |  19.4 |   1.2 |

PHerc0211  share at 128 or more inside the known ink, % (W = written face, Bk = blank face)
| model | W 0° | Bk 0° | W 15° | Bk 15° | W 30° | Bk 30° | W 45° | Bk 45° |
|---|---|---|---|---|---|---|---|---|
| base |  25.3 |   4.3 |  36.8 |  10.8 |  56.5 |  28.5 |  60.8 |  37.3 |
| b43 |  28.5 |   5.8 |  38.3 |  12.7 |  59.0 |  35.2 |  65.4 |  43.0 |
| ctl |  19.7 |   3.2 |  28.8 |   7.9 |  50.3 |  29.1 |  55.7 |  33.7 |
| rot |  45.5 |  11.1 |  48.6 |  14.2 |  56.7 |  20.8 |  60.4 |  25.5 |

PHerc0211  outside the known ink on the written face (band / reference blank), %, and share at 170+ and 200+ inside the ink
| model | out 0° | 170+ 0° | 200+ 0° | out 15° | 170+ 15° | 200+ 15° | out 30° | 170+ 30° | 200+ 30° | out 45° | 170+ 45° | 200+ 45° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base |   1.8 |   8.9 |   0.7 |   3.0 |  16.5 |   1.7 |   6.1 |  29.3 |   2.3 |  10.7 |  31.9 |   2.3 |
| b43 |   1.0 |  10.3 |   0.9 |   3.1 |  17.2 |   2.0 |   6.1 |  29.9 |   2.5 |  19.2 |  33.3 |   1.9 |
| ctl |   0.6 |   7.4 |   0.6 |   2.0 |  11.8 |   0.8 |   5.2 |  24.8 |   1.4 |   9.0 |  26.9 |   1.4 |
| rot |   4.5 |  24.3 |   4.7 |   1.1 |  25.0 |   4.7 |   3.5 |  31.2 |   4.7 |   6.4 |  33.6 |   4.4 |

Seed noise floor: |base (seed 42) - b43 (seed 43)|, points
  PHerc0343  W: 1.0, 0.5, 1.8, 1.7 (max 1.8)   Bk: 1.5, 2.2, 5.8, 0.9 (max 5.8)
  PHerc0211  W: 3.2, 1.5, 2.5, 4.6 (max 4.6)   Bk: 1.5, 1.9, 6.7, 5.7 (max 6.7)

Does ctl still show the failure? (ctl Bk at 30° at least 2 x its level value)
  PHerc0343  ctl Bk 30° 24.7 vs 2 x level 7.0: yes
  PHerc0211  ctl Bk 30° 29.1 vs 2 x level 6.4: yes

P1 false ink when tilted: rot Bk <= half of ctl Bk at 30° and 45°
  PHerc0343 30°: rot 15.5 vs ctl 24.7 (half = 12.3) FAIL; gap +9.2 points, seed floor 5.8
  PHerc0343 45°: rot 15.1 vs ctl 27.0 (half = 13.5) FAIL; gap +11.9 points, seed floor 5.8
  PHerc0211 30°: rot 20.8 vs ctl 29.1 (half = 14.5) FAIL; gap +8.3 points, seed floor 6.7
  PHerc0211 45°: rot 25.5 vs ctl 33.7 (half = 16.9) FAIL; gap +8.2 points, seed floor 6.7
P2 tilt no longer matters: rot Bk at 30°/45° <= 2 x own level Bk + 2 points
  PHerc0343 30°: rot 15.5 vs limit 17.0 PASS
  PHerc0343 45°: rot 15.1 vs limit 17.0 PASS
  PHerc0211 30°: rot 20.8 vs limit 24.2 PASS
  PHerc0211 45°: rot 25.5 vs limit 24.2 FAIL
G1 no harm when level: rot W(0) >= 0.8 x ctl W(0), and rot Bk(0) <= ctl Bk(0) + 2 points
  PHerc0343: W rot 28.1 vs 0.8 x ctl 10.5; Bk rot 7.5 vs ctl + 2 = 5.5 FAIL
  PHerc0211: W rot 45.5 vs 0.8 x ctl 15.8; Bk rot 11.1 vs ctl + 2 = 5.2 FAIL
G2 the written face is still read: rot (W - Bk) at 30°/45° >= 0.8 x own level (W - Bk)
  PHerc0343 30°: 25.9 vs 0.8 x 20.6 = 16.5 PASS
  PHerc0343 45°: 28.5 vs 0.8 x 20.6 = 16.5 PASS
  PHerc0211 30°: 35.9 vs 0.8 x 34.4 = 27.5 PASS
  PHerc0211 45°: 34.9 vs 0.8 x 34.4 = 27.5 PASS

VERDICT by the frozen rules: FAILURE (P1 holds on neither text)
  P2 not all pass; G2 all pass

Against the existing method (PR #2664, read upright = base at 0°): rot at each tilt vs base at 0°
  PHerc0343  base@0°: W 17.8 Bk 3.3 | rot 0°: W 28.1 Bk 7.5 | 15°: W 33.5 Bk 7.6 | 30°: W 41.4 Bk 15.5 | 45°: W 43.6 Bk 15.1
  PHerc0211  base@0°: W 25.3 Bk 4.3 | rot 0°: W 45.5 Bk 11.1 | 15°: W 48.6 Bk 14.2 | 30°: W 56.7 Bk 20.8 | 45°: W 60.4 Bk 25.5

PHerc0211 written face: Pearson r with the winner's reference map, and AUC ink vs blank
  base  0°: r +0.387 auc 0.775 | 15°: r +0.363 auc 0.824 | 30°: r +0.248 auc 0.889 | 45°: r +0.224 auc 0.845
  b43   0°: r +0.403 auc 0.763 | 15°: r +0.361 auc 0.809 | 30°: r +0.261 auc 0.867 | 45°: r +0.208 auc 0.805
  ctl   0°: r +0.349 auc 0.779 | 15°: r +0.299 auc 0.772 | 30°: r +0.226 auc 0.857 | 45°: r +0.210 auc 0.831
  rot   0°: r +0.438 auc 0.842 | 15°: r +0.413 auc 0.876 | 30°: r +0.365 auc 0.881 | 45°: r +0.358 auc 0.855
