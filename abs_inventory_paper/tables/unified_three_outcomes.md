# Three-outcome accounting table

| Comparison                  | Role    | Outcome   | Units                  | One                  | Two                  | Difference              | Rate_ratio        |
|:----------------------------|:--------|:----------|:-----------------------|:---------------------|:---------------------|:------------------------|:------------------|
| Raw                         | Batter  | request   | per 1,000 opportunities | 45.57 [41.18, 49.97] | 44.09 [40.70, 47.48] | 1.48 [-2.67, 5.64]      | 1.03 [0.94, 1.13] |
| Raw                         | Batter  | success   | per 100 challenges      | 46.62 [42.86, 50.38] | 50.95 [48.39, 53.50] | -4.32 [-8.79, 0.14]     | 0.92 [0.83, 1.00] |
| Raw                         | Batter  | yield     | per 1,000 opportunities | 21.25 [18.65, 23.85] | 22.46 [20.47, 24.45] | -1.22 [-4.04, 1.61]     | 0.95 [0.83, 1.08] |
| Overlap: context + geometry | Batter  | request   | per 1,000 opportunities | 42.35 [38.14, 46.55] | 58.21 [53.99, 62.44] | -15.87 [-20.22, -11.51] | 0.73 [0.66, 0.80] |
| Overlap: context + geometry | Batter  | success   | per 100 challenges      | 46.81 [43.06, 50.56] | 44.54 [41.59, 47.49] | 2.27 [-2.08, 6.63]      | 1.05 [0.96, 1.16] |
| Overlap: context + geometry | Batter  | yield     | per 1,000 opportunities | 19.82 [17.31, 22.34] | 25.93 [23.59, 28.26] | -6.10 [-8.85, -3.36]    | 0.76 [0.68, 0.87] |
| Raw                         | Defense | request   | per 1,000 opportunities | 19.99 [17.51, 22.47] | 25.49 [23.75, 27.23] | -5.50 [-7.58, -3.42]    | 0.78 [0.71, 0.87] |
| Raw                         | Defense | success   | per 100 challenges      | 58.31 [54.09, 62.53] | 57.87 [55.08, 60.66] | 0.44 [-3.69, 4.58]      | 1.01 [0.94, 1.08] |
| Raw                         | Defense | yield     | per 1,000 opportunities | 11.66 [10.06, 13.25] | 14.75 [13.48, 16.02] | -3.10 [-4.72, -1.47]    | 0.79 [0.69, 0.90] |
| Overlap: context + geometry | Defense | request   | per 1,000 opportunities | 18.55 [16.53, 20.56] | 33.03 [30.82, 35.24] | -14.48 [-16.56, -12.41] | 0.56 [0.51, 0.62] |
| Overlap: context + geometry | Defense | success   | per 100 challenges      | 58.82 [54.85, 62.79] | 49.41 [46.36, 52.45] | 9.41 [5.37, 13.46]      | 1.19 [1.11, 1.28] |
| Overlap: context + geometry | Defense | yield     | per 1,000 opportunities | 10.91 [9.53, 12.29]  | 16.32 [15.07, 17.57] | -5.41 [-6.78, -4.04]    | 0.67 [0.59, 0.75] |

All intervals 95%, same cluster procedure, t(29). Difference=one−two. Selected success is weighted corrections divided by weighted requests. Raw and overlap targets differ. Holm 6 and simultaneous intervals for the six primary overlap differences are in `primary_six_contrasts.csv`.
