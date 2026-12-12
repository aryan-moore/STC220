# Preliminary statistical results

Every new effect is exploratory and restricted to the 1,339 exploration games. Training games define categorical levels; geometry and sensitivity widths were fixed before effects. Percent/proportion effects below are percentage points. Inferences are conditional on the stated models and samples.

## Main just-outside contrast

| model                                     | estimate             | ci_low               | ci_high             | games   | pitchers   | detectable_80      |
|:------------------------------------------|:---------------------|:---------------------|:--------------------|:--------|:-----------|:-------------------|
| Raw                                       | -0.22147477553296907 | -0.6876147433609965  | 0.24466519229505834 | 1,181   | 766        | 0.665914239754325  |
| Pitcher FE + context                      | -0.13191232950504994 | -0.6259392978427668  | 0.36211463883266687 | 1,339   | 831        | 0.7057528119110239 |
| Pitcher-game FE + context                 | 1.3286349367005084   | 0.31538301370362953  | 2.341886859697387   | 1,339   | 831        | 1.4475027471383983 |
| Pitcher-game FE; no pitch-type adjustment | 1.3391171307130905   | 0.32463475732444536  | 2.3535995041017355  | 1,339   | 831        | 1.4492605334123498 |
| Pitcher-game FE; context support only     | 1.3658409395039295   | -0.27634676583875356 | 3.0080286448466125  | 1,179   | 755        | 2.345982436203833  |

The planned strict comparable sample is empty. The context-only diagnostic was added because of that support failure and is labeled as such in `support_diagnostic_note.json`; it is not a replacement primary specification. The raw estimate uses only 0/1 observations, whereas full fixed-effect fits include all three states and estimate both zero-versus-one and two-versus-one indicators.

## Boundary concentration and specificity

| model                                     | outcome             | estimate              | ci_low                | ci_high              |
|:------------------------------------------|:--------------------|:----------------------|:----------------------|:---------------------|
| Raw                                       | edge2               | -0.292307561756211    | -0.8797602640648081   | 0.29514514055238616  |
| Raw                                       | horizontal_outside2 | 0.0014243498761327966 | -0.2898120594501629   | 0.2926607592024285   |
| Raw                                       | vertical_outside2   | -0.2474942077512643   | -0.5480385925878456   | 0.053050177085317084 |
| Raw                                       | corner_outside2     | 0.024595082342163815  | -0.15253651504493895  | 0.2017266797292666   |
| Raw                                       | far_outside         | 0.48611940288719735   | -0.1456331787523268   | 1.1178719845267213   |
| Raw                                       | deep_inside         | -0.1835720756712622   | -0.7564639659126768   | 0.3893198145701524   |
| Pitcher FE + context                      | edge2               | -0.25310996683692666  | -0.876141978622974    | 0.36992204494912073  |
| Pitcher FE + context                      | horizontal_outside2 | 0.05279439185648171   | -0.25613291546055744  | 0.3617216991735208   |
| Pitcher FE + context                      | vertical_outside2   | -0.23469418768862818  | -0.5437686162879327   | 0.07438024091067628  |
| Pitcher FE + context                      | corner_outside2     | 0.04998746632721098   | -0.13436778841036134  | 0.2343427210647833   |
| Pitcher FE + context                      | far_outside         | 0.19769670190032249   | -0.4183768120964406   | 0.8137702158970855   |
| Pitcher FE + context                      | deep_inside         | -0.02776520915252984  | -0.6521726226124223   | 0.5966422043073625   |
| Pitcher-game FE + context                 | edge2               | -0.7384098223262732   | -2.1750843568067184   | 0.6982647121541717   |
| Pitcher-game FE + context                 | horizontal_outside2 | 0.6267896054325348    | -0.07654103956097769  | 1.3301202504260474   |
| Pitcher-game FE + context                 | vertical_outside2   | 0.25073755692738453   | -0.3863068485834098   | 0.887781962438179    |
| Pitcher-game FE + context                 | corner_outside2     | 0.4511077743406015    | 0.05562536605791717   | 0.8465901826232858   |
| Pitcher-game FE + context                 | far_outside         | 0.03710758292257309   | -1.2672665390654758   | 1.3414817049106222   |
| Pitcher-game FE + context                 | deep_inside         | 0.6230549455310749    | -0.7954950799582003   | 2.0416049710203503   |
| Pitcher-game FE; no pitch-type adjustment | edge2               | -0.7179775317684844   | -2.160784243419234    | 0.7248291798822651   |
| Pitcher-game FE; no pitch-type adjustment | horizontal_outside2 | 0.6432363117208895    | -0.060798922006278545 | 1.3472715454480575   |
| Pitcher-game FE; no pitch-type adjustment | vertical_outside2   | 0.24379511153390146   | -0.3935830377000224   | 0.8811732607678254   |
| Pitcher-game FE; no pitch-type adjustment | corner_outside2     | 0.45208570745831395   | 0.05670896112559727   | 0.8474624537910307   |
| Pitcher-game FE; no pitch-type adjustment | far_outside         | -0.03442517920284182  | -1.3445958648592176   | 1.275745506453534    |
| Pitcher-game FE; no pitch-type adjustment | deep_inside         | 0.6693027319687329    | -0.7448854816625069   | 2.083490945599973    |
| Pitcher-game FE; context support only     | edge2               | -3.47024545839665     | -5.9671793623589195   | -0.9733115544343803  |
| Pitcher-game FE; context support only     | horizontal_outside2 | 0.477667035189804     | -0.6660145666720352   | 1.6213486370516432   |
| Pitcher-game FE; context support only     | vertical_outside2   | 0.2968934806814418    | -0.7739931350427619   | 1.3677800964056452   |
| Pitcher-game FE; context support only     | corner_outside2     | 0.5912804236326724    | 0.0005123256532069131 | 1.182048521612138    |
| Pitcher-game FE; context support only     | far_outside         | 0.43617911415125027   | -1.7553636945270283   | 2.627721922829529    |
| Pitcher-game FE; context support only     | deep_inside         | 1.715238849083536     | -0.5993102861303109   | 4.029787984297382    |

The horizontal, vertical and corner shares sum to the just-outside share. Signed distance, absolute horizontal inches and normalized vertical height are in [adjusted_effects.csv](adjusted_effects.csv). These are secondary outcomes, with no family-wise confirmatory claims. A near-boundary decrease in the supported diagnostic is not evidence for the original edge-targeting mechanism merely because its interval excludes zero.

## Event comparisons

| k   | control     | estimate            | ci_low              | ci_high            | pairs   | unique_controls   | df   |
|:----|:------------|:--------------------|:--------------------|:-------------------|:--------|:------------------|:-----|
| 5   | first_loss  | -0.9615384615384615 | -7.354079421162019  | 5.431002498085096  | 104     | 44                | 43   |
| 5   | success_one | -2.173913043478262  | -10.642773992972216 | 6.294947906015692  | 92      | 32                | 30   |
| 10  | first_loss  | 8.000000000000002   | -8.793732009682142  | 24.793732009682145 | 10      | 7                 | 6    |
| 10  | success_one | -1.4285714285714284 | -12.803829864752792 | 9.946687007609933  | 7       | 6                 | 5    |

The ±5 first-loss comparison is the short-window contrast with useful event counts, but has no multi-bin pretrend assessment. The ±10 figure displays the very small sample rather than concealing it. Intervals use clustered t critical values with the smaller treated-game/control-game/pitcher count minus one degrees of freedom; this remains an approximation under matching and few independent controls. Full pre-bin contrasts and secondary outcomes are in [event_effects.csv](event_effects.csv).

## Prespecified geometry sensitivities

| radius             | outcome   | estimate            | ci_low               | ci_high               |
|:-------------------|:----------|:--------------------|:---------------------|:----------------------|
| 1.432394487827058  | outside1  | 0.8042701877940255  | -0.4341437068657588  | 2.04268408245381      |
| 1.432394487827058  | outside2  | 1.2023050376623403  | -0.4331666559077307  | 2.8377767312324114    |
| 1.432394487827058  | outside3  | 1.662009901690607   | -0.23922236321832457 | 3.563242166599538     |
| 1.432394487827058  | edge1     | -1.830686065269761  | -3.7163184196813996  | 0.054946289141877616  |
| 1.432394487827058  | edge2     | -3.427686840500405  | -5.940093876870076   | -0.915279804130733    |
| 1.432394487827058  | edge3     | -2.6953763601688165 | -5.461302661497519   | 0.07054994115988575   |
| 1.45               | outside1  | 0.9093802258352383  | -0.32600742862995447 | 2.144767880300431     |
| 1.45               | outside2  | 1.3658409395039295  | -0.2763467658387543  | 3.008028644846613     |
| 1.45               | outside3  | 1.7317897477422877  | -0.17097546028885524 | 3.6345549557734307    |
| 1.45               | edge1     | -1.8676894689024524 | -3.7391860747065992  | 0.0038071369016946105 |
| 1.45               | edge2     | -3.47024545839665   | -5.967179362358921   | -0.9733115544343786   |
| 1.45               | edge3     | -2.876396931429777  | -5.660718461653601   | -0.09207540120595333  |
| 1.4721832236000318 | outside1  | 0.8008172751425927  | -0.39903999352686687 | 2.0006745438120523    |
| 1.4721832236000318 | outside2  | 1.25517953542948    | -0.35956594482466875 | 2.8699250156836285    |
| 1.4721832236000318 | outside3  | 1.8237564614129251  | -0.08114688415186838 | 3.728659806977719     |
| 1.4721832236000318 | edge1     | -1.7859193237155495 | -3.6822413030931074  | 0.11040265566200844   |
| 1.4721832236000318 | edge2     | -3.710923416989943  | -6.213832553258512   | -1.2080142807213738   |
| 1.4721832236000318 | edge3     | -2.712656225006141  | -5.4941855679120675  | 0.06887311789978597   |

Because the strict sample is empty, these sensitivities use the explicitly labeled context-only population. They do not certify joint overlap. Every radius/width combination is retained; none replaces the 2-inch primary metric. Family-specific results are in [family_effects.csv](family_effects.csv). State/type/count summaries are in [location_by_type_count.csv](location_by_type_count.csv), with detailed signed-distance histograms in [distance_distributions_by_type_count.csv](distance_distributions_by_type_count.csv). Bins use the same fixed 1/2/3-inch boundaries and 6-inch far-outside cutoff.
