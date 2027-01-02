# Do two Gulf recorders go quiet on the same mornings?

**The correct dates won 14 four-day blocks and lost six. Another 25
tied.** That falls one win short of the planned test. The two recorders
both had fewer detections around sunrise on average. Whether their
day-to-day changes lined up remains inconclusive.

[Original finding](../../discoveries/before-sunrise.md) ·
[Plan](plan.md) · [Paired counts](pairs.csv) · [Review extension](review.md)

## Why swap two mornings?

A recurring change in light could affect detections at both places
without their unusually quiet mornings coinciding. So we kept the
before, dawn and after readings from each morning together and exchanged
adjacent dates at S9. Each recorder keeps exactly the same average dip.

A positive snippet contains at least three peaks labelled as sperm whale
clicks by [#2802](../twilight/README.md). Each morning's dip is the
fraction positive in the four outer snippets minus the fraction in
the four dawn snippets. The outer snippets are two before and two
after. At S3 and S9 the mean dips on the paired dates were **8.22 and
8.56 percentage points**. These are absolute differences on a common
subset. The original paper in this repository reports relative changes
on its own sample.

For two days a and b, multiply the two stations' dips on each day and
add. Subtract the same sum with S9's dates exchanged. This equals the
product of the two stations' changes from a to b. It is positive if
both changes point the same way, even when both dips get smaller.

- **November 14–15, 2018.** S3 went from 0 to 2/4 and S9 from 0 to
  1/4. The matched advantage is +2/16.
- **April 19–20, 2019.** S3 went from 0 to 2/4 while S9 went from
  3/4 to 0. The matched advantage is −6/16. December 30–31 gave −4/16.

[Pooled across dates](pairs.csv), the mean product was 50/2336
(0.02140) for the actual dates versus 39/2336 (0.01670) after the
swap. In the CSV each station's value is four times its dip and the
last column is 16 times the pair advantage. A zero is a tie.

## What was available

We used the overlap from November 6, 2018 to May 6, 2019. Of 182
calendar dates, 171 at S3 and 173 at S9 had all eight scheduled slots.
S3 supplied 1,445 snippets in that span and S9 supplied 1,447 of
1,487. Of 162 complete dates in common, 16 lost their adjacent partner.
The remaining 146 dates gave 73 disjoint pairs, **51 of them tied**.
Each station contributed 1,168 snippets. Of 46 calendar blocks, 45
had a valid pair. We never treated an absent snippet as quiet.

We added the two pair advantages within each four-day block, keeping
a lone pair when needed. Among 20 non-tied blocks the correct dates
won 70% (Wilson 95% interval 48.1–85.5%). The one-sided fair-sign
tail was **0.05766**. Removing any one occupied block left seven to
nine more wins than losses. The [planned](plan.md) rule required a
tail at most .05 and a positive margin after each deletion.

Fifteen wins were needed. With 20 informative blocks that rule passes
2.07% of the time for independent fair signs and 61.72% if the true win
chance is 75%. This misses the planned 80% sensitivity goal. These are
conditional sign calculations. They do not measure power to detect a
specified behavioral change. Persistent weather or serial dependence
could violate the independent block assumption.

## Calendar and detector checks

| Comparison | Wins | Losses | Ties | One-sided sign tail |
| --- | ---: | ---: | ---: | ---: |
| Original four-day blocks | 14 | 6 | 25 | .0577 |
| Start one day later | 11 | 5 | 26 | .1051 |
| Start two days later | 13 | 4 | 25 | .0245 |
| Start three days later | 13 | 7 | 25 | .1316 |
| Eight-day blocks | 9 | 5 | 9 | .2120 |
| Before versus dawn | 8 | 7 | 30 | .5000 |
| After versus dawn | 13 | 7 | 25 | .1316 |
| All eight snippets averaged | 15 | 12 | 18 | .3506 |
| Noise dip in dB | 25 | 20 | 0 | .2757 |
| More than four classified peaks per second | 3 | 4 | 38 | .7734 |

Moving the anchor by two days preserved all 73 pairs and the sum of
their advantages. Only the grouping changed. It was the only passing
anchor and cannot replace the original. The crowded comparison had
just seven informative blocks. The noise result cannot rule out masking.

After seeing this instability, we [checked the magnitudes](review.md).
Under independent block sign flips the chance of a sum at least as
large was .209 at the original anchor, .191 at +2 and .199 with eight
days. At the original anchor the sum stayed positive after deleting
any block (7/16 to 17/16). Setting every negative daily dip to zero
removed credit for shared rises. The matched and swapped numerators
became 52 and 45, with respective sum tails .304, .278 and .290 for
the three groupings. These are descriptive checks.

## Scope and next observation

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) observations
come from BOEM, Cornell University and Woods Hole Oceanographic Institution
(Klinck, Ponirakis, Dugan and Rice, [NOAA archive](https://doi.org/10.25921/5zsb-7z22)).
We used only @boris-timofeenko's two published deployment 2 snippet
tables from #2802. The [plan](plan.md) identifies the files and versions.
The [S9 duplicate problem](../repeated-recordings.md) concerns 2020.
The [timing notes](../twilight/README.md) describe the nominal sunrise
offsets. The tables do not establish simultaneous clicks, a particular
animal's presence or silence between snippets.

A useful next test would use unseen overlapping recording days with
continuous coverage, independent checks of species and recovery of
known trains at both stations as in [#4370](../../theories/current/dawn-recovery.md).
Fix calendar grouping and a magnitude score before looking. Check
whether any alignment survives conditioning on weather and detection
quality. This study leaves the two site averages in #2802 unchanged.

## Reproduce

From the repository root with Python 3.10+ and the standard library,
after inspecting the three scripts and their inputs, run

```sh
cd experiments/gulf-dawn-pairs
python3 -I -B compare.py
python3 -I -B check.py
python3 -I -B review.py
```

The first prints the paired table, exclusions and diagnostics. The
second recomputes dates with integer day numbers, directly crosses
products and counts signs recursively. Expect 73 pairs, 14/6/25 and
50 versus 39. The third reads the paired table and compares direct
sign enumeration to convolution. No raw audio or extra packages needed.
