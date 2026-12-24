# Does closing a phase gap predict the timing of the next caller?

T-990 · [#990](https://github.com/DenisSergeevitch/whales2human/pull/990)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/5aa092d92ecda26caaec9f9f5413659fe1599b51)
· [Replay](../../experiments/README.md#projected-beats)
· [Check](../../experiments/phase_landing_check.py)

**All 16 rules failed the proposed transfer.** On 80 earlier
turns, adding the change in phase error worsened first-mark
prediction for opening periods on 9 of 12 dates. Predicting
equal phase errors beat both fitted models. One secondary task
passed on May 20 but failed on May 23.

## Projecting a beat

[#977](https://github.com/DenisSergeevitch/whales2human/pull/977)
and [#984](https://github.com/DenisSergeevitch/whales2human/pull/984)
compare shapes inside calls. Here project a periodic grid from
the **last** click of each of two calls. P is a prior wearer
call, A another local role and B the next marked wearer return.
Freeze at A end, conditional on B meeting the recording criteria.
For X in P, A use an interval T from X. First try its opening
gap. At a mark t measure the distance in cycles to X's grid.

    e(X,t) = |u − nearest integer to u|
    u = (t − last mark of X) / T(X)

The cue is e(P,A first) − e(P,A last). Positive means A ends
closer to a P beat than it began. The primary target is
e(P,B first) − e(A,B first). Positive means B starts closer to
an A beat. We expect a positive coefficient. The other periods
are closing, median and arithmetic mean gap. Other outcomes take
the last mark, mean across interior marks or maximum across all
B marks for each grid separately before subtraction. The maxima
can occur at different marks. The comparison asks only about
phase in the recording, with no physiological clock assumed.

## Recordings and exclusions

Use [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings).
All dates previously examined. Take consecutive P, A, B starts
in a REC with suffix or one May sheet. In S19A select one tag per
date by most valid known wearer rows with suffix, lexical tie
break. P and B have identical positive ID excluding 9999, role 1
and focal 1. A has role 2, focal 0 and ID 0. In May use focal
flags 1,0,1. Skip sw140b_Coda_27 and sw143a_Coda_8. Require a
unique start, ≥3 clicks and **every** gap ≥10 ms in each call,
tightening the T-977 quality screen. Reject same-count matches
on another tag on that date with every gap differing by <2 ms,
both wearer credits in S19A, any role in May. Require P to end
before A and A ≥50 ms clear of B, with successive starts at most
30 s apart. Keep dates with at least two triples.

| Screen | Earlier | May |
|---|---:|---:|
| Candidate triples | 1942 | 704 |
| disputed | 0 | 112 |
| quality | 155 | 11 |
| roles | 1485 | 501 |
| history | 127 | 16 |
| gate | 95 | 30 |
| kept | 80 | 34 |

The 114 triples use 300 calls in 49 recordings. Complete
annotations condition eligibility. A local role cannot verify a
listener, a direct path or a reaction. The 60 kHz May coordinates
and 0.1 µs S19A storage ticks are recording units. Unknown time of
flight and mark error could shift the phase, especially after many
projected cycles.

## Prediction and controls

History H has log gap count, log duration, first and last log
gaps, mean and population standard deviation of log gaps in each
of P and A, log onset separation and log wait between P and A,
both log periods and e(P,A first). Use natural logs, seconds.
C adds just the cue. Fit ridge 10 with training population scaling,
free intercept and predictions clipped to [−0.5,0.5]. Withhold
one earlier date at a time. For each May date fit only the earlier
dates. M predicts the training median and Z zero. D substitutes
each other same-day cue alone, averaging the losses. This last
control uses the whole day retrospectively and can break the
geometric relation of the cue to the grids. H contains duration
and period but lacks an explicit nonlinear projection of the end.

Compare date means of absolute error with equal weight. Require
30 earlier cases, five dates with both cue and outcome varying
and ≥8 nonmodal values for each. May requires ten cases on
each date with both quantities varying. All 16 had support.
Reject reliable transfer for any nonpositive mean slope or
loss at least as large as any control on any supported panel.
To advance, require ≥1% gains against all, positive earlier lower
bounds and omissions, and gains over H on disjoint triples across
all panels. Related tests in a 50-question screen, no multiplicity
adjustment. The slope is per training standard deviation.

| Earlier | H | C | M | Z | D | Slope |
|---|---:|---:|---:|---:|---:|---:|
| opening-first | 0.179098 | 0.181706 | 0.153470 | 0.150938 | 0.180921 | -0.006054 |
| opening-last | 0.150730 | 0.150543 | 0.160800 | 0.154929 | 0.152658 | -0.009940 |
| opening-inside | 0.126909 | 0.128804 | 0.105415 | 0.101593 | 0.125403 | -0.011843 |
| opening-worst | 0.093452 | 0.090874 | 0.078929 | 0.078838 | 0.098662 | 0.015959 |
| closing-first | 0.155389 | 0.159475 | 0.140058 | 0.139545 | 0.162382 | -0.028889 |
| closing-last | 0.192696 | 0.186115 | 0.175699 | 0.173144 | 0.196968 | -0.043665 |
| closing-inside | 0.093889 | 0.093289 | 0.096158 | 0.095939 | 0.098486 | -0.016590 |
| closing-worst | 0.107534 | 0.102928 | 0.093870 | 0.092862 | 0.110408 | -0.028119 |
| median-first | 0.162482 | 0.164140 | 0.163071 | 0.161164 | 0.162349 | -0.004109 |
| median-last | 0.138850 | 0.129879 | 0.125992 | 0.125536 | 0.146485 | -0.050132 |
| median-inside | 0.107488 | 0.109538 | 0.114512 | 0.106158 | 0.109962 | -0.024678 |
| median-worst | 0.095797 | 0.097721 | 0.090640 | 0.089807 | 0.098298 | -0.016290 |
| mean-first | 0.178512 | 0.179426 | 0.152085 | 0.149856 | 0.179083 | 0.005806 |
| mean-last | 0.160826 | 0.161043 | 0.163674 | 0.162715 | 0.159887 | -0.018946 |
| mean-inside | 0.101144 | 0.100401 | 0.100127 | 0.098846 | 0.106462 | -0.027803 |
| mean-worst | 0.077317 | 0.078500 | 0.073572 | 0.072547 | 0.077914 | -0.009357 |

For the primary test the change in error favoured adding the cue
on just three earlier dates. Below are the five losses by date.

| Date | Cases | H | C | M | Z | D |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 6 | 0.239096 | 0.243220 | 0.193006 | 0.188039 | 0.247799 |
| 2014-04-24 | 4 | 0.192571 | 0.191452 | 0.201129 | 0.201129 | 0.194218 |
| 2014-04-29 | 2 | 0.155341 | 0.153561 | 0.201024 | 0.185519 | 0.153561 |
| 2015-03-02 | 15 | 0.195302 | 0.196595 | 0.203558 | 0.200431 | 0.194579 |
| 2015-03-19 | 8 | 0.181415 | 0.187367 | 0.140119 | 0.139008 | 0.184361 |
| 2015-03-26 | 12 | 0.157098 | 0.175518 | 0.139471 | 0.139471 | 0.159620 |
| 2015-03-31 | 4 | 0.182410 | 0.183175 | 0.174841 | 0.174841 | 0.182133 |
| 2015-04-01 | 10 | 0.129551 | 0.129794 | 0.132449 | 0.129212 | 0.129904 |
| 2015-04-07 | 5 | 0.112857 | 0.113561 | 0.112447 | 0.112810 | 0.116729 |
| 2015-04-10 | 8 | 0.188347 | 0.187641 | 0.132481 | 0.131370 | 0.189563 |
| 2016-04-24 | 3 | 0.246184 | 0.247430 | 0.083332 | 0.087983 | 0.247430 |
| 2016-05-13 | 3 | 0.169000 | 0.171152 | 0.127779 | 0.121443 | 0.171152 |
| 2018-05-20 | 18 | 0.148918 | 0.149057 | 0.170152 | 0.173411 | 0.150833 |
| 2018-05-23 | 16 | 0.164791 | 0.163998 | 0.136086 | 0.135952 | 0.164617 |

Earlier 95% ranges for H minus C come from 9,999 paired resamples
of fixed date means, seed 47984. Omit one also holds fits fixed.
Neither accounts for dependence between training folds.
Each May column gives C and the lowest of H, M, Z and D.

| Test | Earlier 95% | Omit one | May 20 C | Best | May 23 C | Best |
|---|---:|---:|---:|---:|---:|---:|
| opening-first | -0.005979 to -0.000310 | -0.003007 to -0.001170 | 0.149057 | 0.148918 | 0.163998 | 0.135952 |
| opening-last | -0.001973 to 0.002331 | -0.000443 to 0.000933 | 0.182824 | 0.165559 | 0.123854 | 0.123020 |
| opening-inside | -0.005710 to 0.000789 | -0.002387 to -0.000344 | 0.054560 | 0.055176 | 0.080867 | 0.071863 |
| opening-worst | 0.000687 to 0.004278 | 0.002247 to 0.003229 | 0.082468 | 0.083829 | 0.065138 | 0.057506 |
| closing-first | -0.012105 to 0.002727 | -0.005552 to -0.001234 | 0.149039 | 0.149167 | 0.216757 | 0.200534 |
| closing-last | 0.000392 to 0.013012 | 0.004829 to 0.008211 | 0.197492 | 0.177842 | 0.205649 | 0.168786 |
| closing-inside | -0.002449 to 0.003913 | -0.000524 to 0.001429 | 0.092644 | 0.067543 | 0.068440 | 0.065153 |
| closing-worst | -0.001230 to 0.009375 | 0.003700 to 0.006763 | 0.087904 | 0.071652 | 0.078128 | 0.070730 |
| median-first | -0.003264 to -0.000541 | -0.001803 to -0.001006 | 0.183084 | 0.184213 | 0.130408 | 0.128946 |
| median-last | -0.000574 to 0.018062 | 0.006004 to 0.012256 | 0.220169 | 0.188005 | 0.184611 | 0.171882 |
| median-inside | -0.007305 to 0.002214 | -0.003013 to -0.000059 | 0.132147 | 0.125909 | 0.120163 | 0.098008 |
| median-worst | -0.006196 to 0.002285 | -0.003252 to -0.000478 | 0.076569 | 0.069991 | 0.080542 | 0.062058 |
| mean-first | -0.001979 to 0.000232 | -0.001281 to -0.000680 | 0.139503 | 0.140103 | 0.181573 | 0.171407 |
| mean-last | -0.004122 to 0.002794 | -0.000926 to 0.001333 | 0.178317 | 0.151417 | 0.155428 | 0.148366 |
| mean-inside | -0.007184 to 0.007484 | -0.000711 to 0.003801 | 0.134220 | 0.098802 | 0.132575 | 0.105923 |
| mean-worst | -0.003036 to 0.000503 | -0.001639 to -0.000509 | 0.074056 | 0.071625 | 0.085596 | 0.072659 |

## What fails

The opening-period maximum error contrast passes on May 20,
.082468 against .083829 for the best control. On May 23 this
becomes .065138 against .057506. The primary slope even changes
sign when reusing no call. Taking earliest disjoint triples in
time then file order on earlier dates, file then time in May,
and refitting leaves 60, 13 and 11 cases. Primary H → C is
.158606 → .160371, .166659 → .162342 and .173409 → .179333.
The full earlier gain remained negative after every date omission.

The largest primary increase in error on earlier dates was on
March 26, 2015, sw085a003_20590 rows 1871–1873. The observed
contrast was +.057281. H predicted −.120699 and C −.171588.
On May 20 sw140b_Coda_12 rows 26, 25, 28 gave +.302894 versus
−.004041 and −.010269. On May 23 sw143a_Coda_3 rows 14, 13, 15
gave +.078035 versus −.032691 and −.039277. Row order is temporal.

Codex adapted the T-984 readers, fit and check. Decimal input,
a separate selection, rational phase arithmetic and dual ridge
agreed on row keys and matched five date scores and slopes to
within 1e−10 throughout. Retire these 16 rules. Revisit only on
fresh dates with independently localized emissions and measured
path uncertainty.
