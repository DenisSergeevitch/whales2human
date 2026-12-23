# Does the intervening rhythm point back to an older call?

T-984 · [#984](https://github.com/DenisSergeevitch/whales2human/pull/984)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/91f76968d2b7840e7e674eaa6fb689285b94efb6)
· [Replay](../../experiments/README.md#older-wearer-call)
· [Check](../../experiments/older_call_check.py)

**The best-looking earlier feature lost on both May dates.**
Across 70 earlier turns, knowing whether an intervening call's
duration was closer to the wearer's older or more recent duration
raised mean absolute error from .057317 to .065358 in log units.
Repeating the more recent value scored .028434. Retire the 16
specified transfers.

## The question

[#977](https://github.com/DenisSergeevitch/whales2human/pull/977)
asked about deviations from each call's own tempo. Here take the
last two earlier calls in the wearer's slot, Q then P. A comes
from another local role and B is the next marked wearer call.
Freeze at A end given an eligible B. For a scalar measurement f,
define the contrast for X as

    |f(X) − f(P)| − |f(X) − f(Q)|

Positive means closer to Q. Does adding A's contrast help predict
B's, with a positive coefficient? A and B could seem to agree
simply because they share P and Q. Keep both references fixed
when replacing A. The contrast saturates once X lies outside
the interval between P and Q, and is zero for equal references.

Use [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings).
All dates previously studied. Take consecutive P, A, B starts
in one REC with suffix or one May sheet. Require known wearer ID
(exclude 9999), role 1 and focal 1 for Q, P and B on earlier
dates, local role 2 with ID 0 and focal 0 for A. Use only the
tag with most valid known wearer rows per earlier date, lexical
tie break. In May use focal flags 1,1,0,1. These local credits
cannot establish sound path, a listener or causation.

Require ≥3 clicks, valid positive gaps, first two gaps ≥10 ms
and unique onsets. Reject same-count alternate-tag copies with
every gap differing by <2 ms on that date, both wearer credits
in S19A and any roles in May. Skip sw140b_Coda_27 and
sw143a_Coda_8. P ends before A, successive starts P to A and
A to B at most 30 s apart. A ends ≥50 ms before B begins. Take
the latest earlier Q of the same wearer before P in this file,
including when other roles intervened. Discard the case if Q
fails quality or does not end strictly before P within 60 s.
Require two cases per date. Complete annotations condition the
test. No inference from absent marks.

| Screen | Earlier | May |
|---|---:|---:|
| Candidate triples | 1942 | 704 |
| Disputed sheets | 0 | 112 |
| Quality | 107 | 11 |
| Roles | 1526 | 501 |
| History | 132 | 16 |
| Clearance | 96 | 30 |
| Q absent | 9 | 3 |
| Q failed | 1 | 1 |
| Single case | 1 | 0 |
| Kept | 70 | 30 |

The 100 quadruples use 321 calls in 44 recordings on 13 dates.
The disjoint test keeps the earliest quadruples without any
shared row, in time order then file on earlier dates, by file
then onset in May. Refit throughout. This leaves 44 on ten
earlier days, ten on May 20 and nine on May 23.

## What else could predict the answer?

For P, A and Q, use log gap count, log duration, first and last
log gaps, mean and population standard deviation of log gaps.
Add log P to A start difference, log wait P to A and Q to P,
f(Q), f(P) and their absolute difference. H is this history.
C adds A's contrast. Fit ridge 10, training population scaling,
free intercept. Hold out each earlier date in turn. Fit all
earlier dates for each May test. Also score training median M,
equidistance Z (zero), exact return to P (negative absolute
difference), and D, replacing A in the added contrast with each
other same-day A and averaging the losses. D is retrospective.
Use natural logs, durations in seconds and all gaps. Compare
absolute errors by date, equally weighted.

For the first eight rows use log duration, log click count,
log mean, median, shortest, longest, first and last gap.
Lead, tail and change are log ratios second to first, last to
penultimate and last to first. Range and scatter use log gaps
(population SD for scatter). Concentration sums squared gap
shares, centre averages gap positions from 0 to 1 weighted by
those shares, jumps averages absolute successive log changes.

| Earlier | H | C | M | Z | P | D | Slope | H wins by adding A /11 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duration | 0.057317 | 0.065358 | 0.078700 | 0.081176 | 0.028434 | 0.065000 | 0.002200 | 2 |
| count | 0.031863 | 0.032602 | 0.056499 | 0.056499 | 0.012546 | 0.031758 | 0.034562 | 6 |
| mean | 0.040247 | 0.055941 | 0.070733 | 0.073514 | 0.022739 | 0.055757 | 0.004140 | 5 |
| median | 0.056912 | 0.061207 | 0.093485 | 0.093084 | 0.038308 | 0.060859 | 0.004696 | 5 |
| shortest | 0.098051 | 0.111065 | 0.094475 | 0.093932 | 0.081672 | 0.114521 | 0.059253 | 5 |
| longest | 0.043763 | 0.054016 | 0.079880 | 0.080769 | 0.046210 | 0.053799 | -0.010640 | 3 |
| first | 0.079268 | 0.096571 | 0.089492 | 0.088974 | 0.070428 | 0.097760 | 0.045121 | 6 |
| last | 0.088107 | 0.091076 | 0.070332 | 0.072605 | 0.039737 | 0.090303 | -0.019694 | 6 |
| lead | 0.103999 | 0.098931 | 0.070226 | 0.069519 | 0.104447 | 0.097306 | 0.051430 | 8 |
| tail | 0.122494 | 0.119422 | 0.106205 | 0.107516 | 0.074220 | 0.120234 | 0.048659 | 7 |
| change | 0.106220 | 0.093304 | 0.092059 | 0.092314 | 0.088438 | 0.092981 | 0.064576 | 8 |
| range | 0.108289 | 0.110544 | 0.088938 | 0.089806 | 0.124541 | 0.107821 | 0.039984 | 5 |
| scatter | 0.037713 | 0.037547 | 0.031383 | 0.032134 | 0.043543 | 0.036360 | 0.008898 | 7 |
| concentration | 0.010201 | 0.009898 | 0.015525 | 0.015739 | 0.005839 | 0.009671 | 0.008790 | 6 |
| centre | 0.009445 | 0.008223 | 0.010484 | 0.010045 | 0.010115 | 0.008415 | 0.004720 | 8 |
| jumps | 0.056614 | 0.055863 | 0.043885 | 0.043351 | 0.067530 | 0.054906 | 0.014086 | 7 |

### Earlier date detail and May transfer

| Earlier date | Cases | Duration H | Duration C | Repeat P | Centre H | Centre C |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 6 | 0.082759 | 0.084270 | 0.086663 | 0.015339 | 0.013047 |
| 2014-04-24 | 4 | 0.027407 | 0.027360 | 0.034648 | 0.002308 | 0.002380 |
| 2015-03-02 | 15 | 0.086488 | 0.087448 | 0.085550 | 0.011815 | 0.011223 |
| 2015-03-19 | 8 | 0.035496 | 0.035568 | 0.017935 | 0.006256 | 0.005672 |
| 2015-03-26 | 9 | 0.043598 | 0.043877 | 0.014648 | 0.006824 | 0.007487 |
| 2015-03-31 | 3 | 0.056708 | 0.056708 | 0.000000 | 0.001969 | 0.002229 |
| 2015-04-01 | 10 | 0.037157 | 0.037158 | 0.028397 | 0.009748 | 0.009488 |
| 2015-04-07 | 3 | 0.096444 | 0.179163 | 0.028829 | 0.020913 | 0.019318 |
| 2015-04-10 | 7 | 0.028160 | 0.029496 | 0.008372 | 0.005285 | 0.003472 |
| 2016-04-24 | 2 | 0.116908 | 0.118564 | 0.000000 | 0.011712 | 0.007719 |
| 2016-05-13 | 3 | 0.019363 | 0.019330 | 0.007729 | 0.011727 | 0.008416 |

The last table gives the earlier interval and omission range for
gain H minus C. Each May pair is C and the **lowest** control
error among H, M, Z, P and D for that day. Each date has 15 cases.

| Feature | Earlier 95% | Omit one | May 20 C | Best | May 23 C | Best |
|---|---:|---:|---:|---:|---:|---:|
| duration | -0.023100 to -0.000272 | -0.008850 to -0.000573 | 0.075868 | 0.045344 | 0.100534 | 0.088852 |
| count | -0.007616 to 0.005654 | -0.002302 to 0.001739 | 0.071435 | 0.032708 | 0.083536 | 0.058365 |
| mean | -0.047141 to 0.000213 | -0.017354 to -0.000019 | 0.113846 | 0.074155 | 0.071013 | 0.058106 |
| median | -0.012595 to 0.000544 | -0.004979 to -0.000368 | 0.134616 | 0.074764 | 0.090466 | 0.067769 |
| shortest | -0.044254 to 0.007514 | -0.016497 to 0.001281 | 0.077182 | 0.044663 | 0.170856 | 0.104680 |
| longest | -0.027492 to -0.000162 | -0.011666 to -0.002037 | 0.125841 | 0.081559 | 0.063941 | 0.059035 |
| first | -0.060148 to 0.007120 | -0.020672 to 0.003381 | 0.108443 | 0.072631 | 0.088893 | 0.033245 |
| last | -0.011220 to 0.004451 | -0.005043 to -0.000380 | 0.114064 | 0.085206 | 0.173684 | 0.128309 |
| lead | -0.004412 to 0.014300 | 0.002213 to 0.008220 | 0.103566 | 0.072303 | 0.053499 | 0.031700 |
| tail | -0.010346 to 0.017731 | -0.001153 to 0.006056 | 0.117466 | 0.087622 | 0.110196 | 0.094340 |
| change | -0.000351 to 0.028569 | 0.006588 to 0.015916 | 0.137614 | 0.103860 | 0.129046 | 0.095879 |
| range | -0.008839 to 0.002986 | -0.003473 to 0.000521 | 0.104327 | 0.093207 | 0.150637 | 0.112097 |
| scatter | -0.002140 to 0.002076 | -0.000355 to 0.001133 | 0.033766 | 0.032320 | 0.050671 | 0.041476 |
| concentration | -0.002049 to 0.002833 | -0.000556 to 0.000967 | 0.018175 | 0.011586 | 0.021348 | 0.013093 |
| centre | 0.000410 to 0.002114 | 0.000945 to 0.001411 | 0.013985 | 0.010161 | 0.020778 | 0.012976 |
| jumps | -0.003660 to 0.004544 | -0.000501 to 0.002586 | 0.040648 | 0.040130 | 0.054212 | 0.037970 |

## Why the promising centre result does not transfer

Centre won against history on eight earlier dates, .008223
versus .009445. That gain was positive on every single-date
omission. Against replacing the other call the gain was only
.000193 with a 95% interval from −.000442 to +.000721. Without
shared calls even repeating P beat C (.008372 vs .008825).
On May 20 C beat H, .013985 versus .015543, but equidistance
scored .010161. On May 23 C lost to H, .020778 versus .020210.

For the primary duration result the worst extra loss was on
7 April 2015, S19A lines 2847, 2849, 2850, 2851. B's contrast
was −.792538. H predicted −.575779, C moved it to −.307472.
Without any shared calls the earlier errors were .074850 and
.094972, compared with .041514 for repeating P.

Each earlier comparison had ≥30 cases, ≥5 days with both values
varying and ≥8 nonmodal values of both. For support alone we
collapse numerical noise at 12 decimals. May requires ten cases
per date with both values varying. Failure in any supported full
panel follows from a nonpositive mean slope or error no lower
than a control. Fifteen features failed earlier. Centre was mixed.
All 16 failed on each May date. Advancement required ≥1% gains
over all controls, positive earlier lower limits and omissions,
and gains over H without shared calls on all three panels.
Intervals use 9,999 paired resamples of fixed earlier date errors,
seed 46977. They omit training and repeated-animal uncertainty.
The May cases cannot establish a general effect. This is one
family in a 50-question screen without multiplicity adjustment.

### Two checks added after scoring

For duration and centre only, restrict each prediction to the
possible range ±|f(P)−f(Q)|. Earlier duration H and C became
.041399 and .049577. Centre retained its improvement over H,
.008320 to .007550, but again lost to equidistance on May 20
and history on May 23.

Separately omit all of 31 March 2015 including the 4.8 µs gap
on line 2197 flagged in #977, and refit without clipping. Earlier
duration loss rose .057691 to .066993. Both May differences
against H reversed to tiny improvements below .000001 with a
negative coefficient. Centre lost again to history on May 23.
Neither diagnostic changes the original decision.

Codex checked all locators, means, slopes and control losses
using a separate decimal reader, a saturated piecewise contrast
and dual ridge. Test any future centre forecast against exact
repetition and equidistance on fresh independently localized
returns, after checking the late marks against the audio.
