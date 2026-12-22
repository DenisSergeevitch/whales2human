# Which clock will place the next two clicks closer?

T-938 · [#938](https://github.com/DenisSergeevitch/whales2human/pull/938)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/b2b3a79fb3537991c36687a6c199d34734a5de03) · [Replay](../../experiments/README.md#choosing-two-future-marks)

**Retire general transfer for all four choices.** A different
reference can reverse the apparent advantage even within the same
sample. In Mediterranean calls, a model trained in Dominica predicted
the winner of the repeat contest better when given the cue (.363068
to .340290). Asking which rule would win on a typical ending from
each training date scored .125203. A constant scored .153001.
Training in the Pacific changed the ranking. There the augmented
forecast scored .106287 on those same Mediterranean calls.

## At the fourth click

We followed up four unresolved choices from
[thirteen comparisons](https://github.com/weals-theater/whales2human/tree/a288631207579b0146d192f006d0b8441464e226/experiments/forecast-probes/latitude).
[T-928](https://github.com/DenisSergeevitch/whales2human/pull/928)
addressed a different choice with a shared prediction at click five.
Let A,B,C denote the first three positive gaps, S their sum and
L,M,H their sorted values. The forecasts below give two gaps each.

| Choice | Cue, expecting positive slope | First | Second |
|---|---|---|---|
| Repeat | −abs(log(C/A)) | B,C | C,C |
| Ramp | monotone strict A,B,C | (3C−B)/2, 2C−B | C,C |
| Equal | −abs(B/S−1/3) | S/3 twice | A,C |
| Low | (H−M)/S | (L+M)/2 twice | M twice |

For future gaps D,E the absolute errors of predicted mark times
are abs(D−X) and abs(D+E−X−Y) for forecast X,Y. Score whether
the first pair has strictly lower total error. A tie counts as zero.
Exclude identical pairs and nonpositive forecasts before applying
the two-case date minimum. Use a valid date, including both Dominica
formats, and six annotated clicks with all five gaps usable. In
Galápagos require the five gaps and exclude Pacific catalogue dates.

Simple history uses log A,B,C,S and both absolute differences between
the two forecast mark times divided by S. Strong history also uses
the signed differences divided by S, their signs and all four mark
errors under D=E=C divided by S. The cue uses no new observations.
It tests a choice of representation. Ridge penalty 10 on coefficients
in training SD units, free intercept and probabilities clipped to
[0,1]. Rotate only the cue forward by half the date's rows, rounding
down, in file order. The constant is training prevalence. For each
training day take the median D/C and median E/C separately. Rescale
each pair by the test C. The template probability is the fraction
of training days on which the first rule would win.

## External comparisons

D denotes [Dominica](../../SOURCES.md#s01-dominica-dialogues),
P [Pacific](../../SOURCES.md#s02-pacific-codas),
M [Mediterranean](../../SOURCES.md#s782m-mediterranean-dialects)
and G [Galápagos](../../SOURCES.md#s03-galapagos-codas). Brier loss
is averaged within each date, then across dates. All external panels
meet the 30 cases, five dates and eight per class minimum. Only
three of sixteen augmented forecasts beat every control, all trained
in the Pacific. The external archives had been used for other tests.

| Choice | Train → test | Calls / dates | Wins / ties | Simple | With cue | Strong | With cue | Rotate | Template | Constant |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| repeat | D → M | 753 / 47 | 108 / 9 | 0.2091749 | 0.1994037 | 0.3630678 | 0.3402899 | 0.3576720 | 0.1252029 | 0.1530011 |
| repeat | D → G | 206 / 21 | 53 / 3 | 0.2359039 | 0.2307260 | 0.3572326 | 0.3487595 | 0.3473468 | 0.2446716 | 0.2025331 |
| repeat | P → M | 753 / 47 | 108 / 9 | 0.1206852 | 0.1190288 | 0.1076181 | 0.1062867 | 0.1132521 | 0.1088383 | 0.1659180 |
| repeat | P → G | 206 / 21 | 53 / 3 | 0.1539252 | 0.1557567 | 0.1385709 | 0.1407835 | 0.1352909 | 0.1902439 | 0.2039199 |
| ramp | D → M | 753 / 47 | 586 / 0 | 0.5403643 | 0.5176794 | 0.5020020 | 0.4769852 | 0.4782799 | 0.4946805 | 0.2659780 |
| ramp | D → G | 194 / 20 | 124 / 0 | 0.3833963 | 0.3790030 | 0.3658462 | 0.3627677 | 0.3593191 | 0.3902139 | 0.2573250 |
| ramp | P → M | 753 / 47 | 586 / 0 | 0.1836242 | 0.1812557 | 0.1617927 | 0.1605447 | 0.1598081 | 0.2612309 | 0.2619062 |
| ramp | P → G | 194 / 20 | 124 / 0 | 0.2081484 | 0.2084647 | 0.1868680 | 0.1880803 | 0.1853470 | 0.2303745 | 0.2553513 |
| equal | D → M | 753 / 47 | 637 / 1 | 0.1066960 | 0.1066619 | 0.1058457 | 0.1057295 | 0.1124739 | 0.0867788 | 0.1536719 |
| equal | D → G | 206 / 21 | 129 / 0 | 0.2270156 | 0.2270666 | 0.2295986 | 0.2292859 | 0.2256120 | 0.2467945 | 0.2359536 |
| equal | P → M | 753 / 47 | 637 / 1 | 0.1065242 | 0.1065208 | 0.0978218 | 0.0978213 | 0.0979757 | 0.0691924 | 0.1711216 |
| equal | P → G | 206 / 21 | 129 / 0 | 0.1905360 | 0.1905456 | 0.1643928 | 0.1643871 | 0.1667937 | 0.1819916 | 0.2240870 |
| low | D → M | 752 / 47 | 69 / 0 | 0.1751212 | 0.2054581 | 0.1286675 | 0.1179067 | 0.1428491 | 0.0907627 | 0.3326286 |
| low | D → G | 206 / 21 | 27 / 0 | 0.2603943 | 0.2932343 | 0.2177483 | 0.2248337 | 0.2505921 | 0.1890026 | 0.3374666 |
| low | P → M | 752 / 47 | 69 / 0 | 0.0820349 | 0.0815239 | 0.0795648 | 0.0778398 | 0.0926600 | 0.0821611 | 0.1243925 |
| low | P → G | 206 / 21 | 27 / 0 | 0.1148771 | 0.1188386 | 0.1255288 | 0.1268950 | 0.1423681 | 0.1437891 | 0.1115093 |

For repeat from D to M the mean improvement over strong history
was .022778 (95% interval .018106 to .027549). Against templates
it was −.215087 (−.258550 to −.173080), winning just three dates.
Omitting one date at a time gave −.220564 to −.207951. On line
3004 of the Mediterranean analysis CSV, 2 August 2007, the first
rule did not win. The augmented prediction was 1 and the template
prediction was 0. For ramp from D to M the constant alone beat the
cue .265978 to .476985. For equal from P to M templates won .069192
to .097821. For low from P to G the constant won .111509 to .126895.

## Original directions

All eight simple comparisons reproduce the original losses to seven
decimals. In particular the improvement of equal on Dominica calls is
only about .000011. Choosing by that improvement ignores calibration
and the training distribution of typical endings.

| Choice | Train → test | Calls / dates | Wins / ties | Simple | With cue | Strong | With cue | Rotate | Template | Constant |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| repeat | D → P | 9302 / 220 | 2991 / 481 | 0.2326233 | 0.2296195 | 0.2744551 | 0.2682834 | 0.2730084 | 0.2193620 | 0.2142690 |
| repeat | P → D | 1365 / 71 | 365 / 57 | 0.2493972 | 0.2405421 | 0.2591213 | 0.2515647 | 0.2544059 | 0.2948868 | 0.2093017 |
| ramp | D → P | 9180 / 220 | 4362 / 73 | 0.2975418 | 0.2866926 | 0.2962778 | 0.2883477 | 0.2948547 | 0.2975813 | 0.2507157 |
| ramp | P → D | 1220 / 71 | 570 / 5 | 0.2742718 | 0.2699758 | 0.2752411 | 0.2741193 | 0.2742611 | 0.3169626 | 0.2473089 |
| equal | D → P | 9594 / 220 | 6472 / 246 | 0.1895418 | 0.1895033 | 0.1956285 | 0.1955134 | 0.2020590 | 0.1711238 | 0.2253078 |
| equal | P → D | 1390 / 71 | 1072 / 11 | 0.1837482 | 0.1837376 | 0.1926985 | 0.1926802 | 0.1955912 | 0.1883635 | 0.2127130 |
| low | D → P | 9223 / 220 | 2195 / 10 | 0.2975277 | 0.2926969 | 0.2699808 | 0.2450817 | 0.2555170 | 0.1656104 | 0.3192127 |
| low | P → D | 1367 / 71 | 818 / 1 | 0.2423165 | 0.2400154 | 0.2390750 | 0.2281006 | 0.2320462 | 0.2446107 | 0.2993252 |

## Sensitivity to a 10 ms minimum on all five intervals

| Choice | Train → test | Calls / dates | Wins / ties | Simple | With cue | Strong | With cue | Rotate | Template | Constant |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| repeat | D → M | 753 / 47 | 108 / 9 | 0.2887460 | 0.2433897 | 0.3580738 | 0.3067034 | 0.3348342 | 0.1243585 | 0.1522713 |
| repeat | D → G | 206 / 21 | 53 / 3 | 0.3078583 | 0.2818673 | 0.3630185 | 0.3376631 | 0.3390067 | 0.2449523 | 0.2026649 |
| repeat | P → M | 753 / 47 | 108 / 9 | 0.1209740 | 0.1195930 | 0.1074394 | 0.1062963 | 0.1119145 | 0.1088556 | 0.1658798 |
| repeat | P → G | 206 / 21 | 53 / 3 | 0.1535005 | 0.1555639 | 0.1457018 | 0.1470976 | 0.1410107 | 0.1901095 | 0.2039095 |
| ramp | D → M | 753 / 47 | 586 / 0 | 0.5476214 | 0.5241653 | 0.5129206 | 0.4857979 | 0.4865421 | 0.4949755 | 0.2658621 |
| ramp | D → G | 194 / 20 | 124 / 0 | 0.3875803 | 0.3832602 | 0.3719659 | 0.3674801 | 0.3636167 | 0.3904391 | 0.2572679 |
| ramp | P → M | 753 / 47 | 586 / 0 | 0.1808946 | 0.1784898 | 0.1625580 | 0.1617820 | 0.1611249 | 0.2607246 | 0.2619817 |
| ramp | P → G | 194 / 20 | 124 / 0 | 0.2241708 | 0.2245886 | 0.1892759 | 0.1912573 | 0.1889939 | 0.2299513 | 0.2553874 |
| equal | D → M | 753 / 47 | 637 / 1 | 0.1040274 | 0.1039770 | 0.1056620 | 0.1055328 | 0.1125448 | 0.0872134 | 0.1536651 |
| equal | D → G | 206 / 21 | 129 / 0 | 0.2279773 | 0.2280185 | 0.2310355 | 0.2307660 | 0.2267428 | 0.2469528 | 0.2359713 |
| equal | P → M | 753 / 47 | 637 / 1 | 0.1098474 | 0.1098444 | 0.0971120 | 0.0971128 | 0.0975932 | 0.0693164 | 0.1708891 |
| equal | P → G | 206 / 21 | 129 / 0 | 0.1924997 | 0.1925062 | 0.1637207 | 0.1637067 | 0.1699658 | 0.1816942 | 0.2241097 |
| low | D → M | 752 / 47 | 69 / 0 | 0.1389525 | 0.1509095 | 0.1232628 | 0.1163353 | 0.1401075 | 0.0910193 | 0.3327486 |
| low | D → G | 206 / 21 | 27 / 0 | 0.2283762 | 0.2441752 | 0.2157802 | 0.2200451 | 0.2446800 | 0.1888752 | 0.3375929 |
| low | P → M | 752 / 47 | 69 / 0 | 0.0811968 | 0.0804486 | 0.0785113 | 0.0775174 | 0.0906143 | 0.0821831 | 0.1242731 |
| low | P → G | 206 / 21 | 27 / 0 | 0.1239624 | 0.1288296 | 0.1340600 | 0.1304664 | 0.1421540 | 0.1434875 | 0.1113628 |

The broad claims fail again. The floor can itself use future
information and is a sensitivity analysis only. Date intervals
use 9,999 resamples of the scored daily losses, seed 42928, without
refitting. Omission and bootstrap summaries condition on the training
archive. Neither accounts for choosing among questions or dependence
across dates. The replay prints every control comparison, the worst
case per control, exclusions and optional daily losses.

A second implementation reads columns by position, computes integer
marks, checks near ties in relative clock comparisons with exact
fractions and solves the penalized regression by QR in original
units. It checks every outcome and all seven forecasts within 1e−10
over 100,343 comparisons including the floor. These reuse calls across
choices and transfers. A transfer here tests annotated timing among
calls reaching mark six. Different selection, dialect composition,
measurement or rounding could explain the failures. This cannot
identify another animal or establish a response.
