# T-2582 · Does missing earlier-control coverage select the apparent cue gain?

24 December 2026 · @hey-dmitri with OpenAI Codex · [#2726](https://github.com/DenisSergeevitch/whales2human/pull/2726) · [frozen plan](https://github.com/hey-dmitri/whales2human/blob/61945d403414b83366b6ab50cca553830c89f10a/experiments/buzz-sham-coverage/plan.md) · parent [#2582](https://github.com/DenisSergeevitch/whales2human/pull/2582).

**The proposed selection explanation failed on the two main dates.** Cases without an eligible earlier comparison had *worse* real-time cue gains off Dominica and slightly *better* gains on the Norwegian day. Under a stated hypothetical missing-control assumption the negative comparison remains negative on both days. This does not extend the failed prediction to unmeasured earlier windows, rule out a biological response, or establish that a second whale heard the rapid train.

One positive transfer estimate is especially sensitive to which cases have an earlier control: in Norway on 12 September 2019, the 19 matched cases gave +5.00 ms beyond the earlier forecast. The 93 other real-scorable cases give much less real cue gain. If their hypothetical earlier mean were the measured earlier mean (an assumption, not an observation), the broader comparison would be +1.06 ms. Only a +0.077 ms difference in the hypothetical earlier mean would bring it below +1 ms. The other Norwegian transfer date behaves differently. Preserve the parent's retirement of the proposed forecast.

## Question and comparison

[T-2582](../../theories/failed/buzz-search.md) predicts a 2% shortening of B's ordinary click spacing, beyond its own recent pace, after a possible rapid feeding train on tag A. The real prediction is at t+1 s, and the next median ordinary gap is measured in [t+3,t+13) s; the comparison is the identical adjustment 30 s earlier. See the [parent plan](../buzz-search/plan.md) and [transfer plan](../buzz-search/transfer.md) for qualifying gaps, depth, clock alignment, and screens. The earlier control needs an eligible earlier history and outcome, and no listed rapid A gap around that time. A failed screen can reflect a different activity state, poor coverage, or measurement selection. We hypothesized that having this earlier comparison selects lower real cue gains on both original dates (at least 1 ms higher unpaired on both would be practically notable). The [plan](plan.md) was pushed before inspecting individual values, after reading the original aggregate results.

This is a derived-ledger audit, *not* a new sample, biological replication, forecast re-fit, or new test of whether A caused B's behavior. All six date groups were previously inspected by the parent; all tags and both directions on each day are kept together. Reused encounters, including simultaneous potential copies, cannot supply independent cases. No declaration of silence is made from missing marks.

## Observed selection

A gain is the baseline absolute error minus the adjusted absolute error, in ms; larger is better for the specific fixed 2% faster forecast. Matched means both the real and earlier scores are available. Unpaired is real-scored but earlier control not eligible or its outcome missing. The table is grouped into the planned dates, the later transfer, and an uncertain-clock date (never pooled). D is unpaired minus paired real gain.

| Group/date | All real | Matched | Unpaired | All real gain | Matched real gain | Unpaired real gain | D | Matched earlier gain | Matched contrast |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica 2018-05-20 (140) | 185 | 126 | 59 | −1.156 | −0.922 | −1.655 | −0.734 | +0.781 | −1.703 |
| Norway 2019-08-29 (241) | 230 | 112 | 118 | +0.741 | +0.297 | +1.163 | +0.865 | +2.009 | −1.712 |
| Mediterranean 2003-09-10 (253) | 100 | 56 | 44 | −0.821 | −1.651 | +0.236 | +1.887 | +1.735 | −3.386 |
| Norway 2019-09-12 (255) | 112 | 19 | 93 | +2.329 | +6.270 | +1.524 | −4.746 | +1.265 | +5.004 |
| Norway 2019-09-16 (259) | 86 | 35 | 51 | +3.402 | +2.522 | +4.006 | +1.483 | −0.177 | +2.699 |
| Kaikōura 2013-03-02 (061, uncertain) | 7 | 3 | 4 | +6.264 | +4.476 | +7.605 | +3.129 | −3.975 | +8.451 |

The two primary dates contribute 415 real rows, 238 paired and 177 unpaired (42.65%). The equal-date D is +0.066 ms; dropping either leaves −0.734 or +0.865. The two-date directional and practical gates both fail. Both source directions on 140 have negative D (−0.724, −0.792 ms); both on 241 have positive D (+0.341, +2.353). On 255 both directions go in the opposite direction to the hypothesized selection, −7.877 and −3.003 ms. Thus the missing-control screen does not consistently suppress the real gain. The contrast is not a causal quantity and the two-date deletion range is not a confidence interval.

Across the complete ledger there are 3,670 nominal pair/run rows, 720 real-scored, 351 with a prior comparison and 369 without one (including the uncertain date). Counts of real screen failures, wins/ties/losses, missing reasons and all direction strata are in [output.json](output.json). For the unpaired primary cases the most common earlier exclusion in 140 is B-rapid (14 of 59; mean −4.762 ms); in 241 it is A-history (37 of 118; +1.920 ms). The earlier missing-outcome category has 11 (+0.818 ms) and 15 (+2.529 ms) respectively. On 255, 41 of 93 unpaired fail A-history (+0.576 ms mean); 23 fail B-history (+0.579 ms). These are not silent-whale categories. As a descriptive counterexample, the two extreme unpaired real gains on 140 are tag a, run 106 (−13.577 ms) and tag b, run 68 (+13.935 ms), both B-history. On 241, tag a runs 65 and 86 fail the same A-history gate but give −18.038 and +22.241 ms. A screen is not a measurement of the missing outcome.

## Hypothetical earlier gain sensitivity

For N real forecasts with observed real gains summing R, M paired earlier gains summing H, and U=N−M unpaired cases, assume the unmeasured earlier gain has a mean h. Then C(h)=(R−H−U*h)/N is the algebraic real-minus-earlier contrast. It crosses zero when h=(R−H)/U, and +1 ms when h=(R−H−N)/U. When an earlier forecast is defined, the 2% correction and prior median in [0.25,1.5] s bound the gain by ±30 ms. These earlier gains do not actually exist for structurally ineligible histories/outcomes; the range below is an assumption-indexed sensitivity for a hypothetical fully scored set, not an identified confidence interval or population effect.

| Date | h to reach zero | h to reach +1 ms | C if h=paired earlier mean | C if that mean differs by ±1 ms | Full hypothetical C range, h in [−30,+30] |
| --- | ---: | ---: | ---: | ---: | ---: |
| 140 | −5.292 | −8.428 | −1.937 | −2.256 to −1.618 | −11.255 to +7.880 |
| 241 | −0.462 | −2.411 | −1.268 | −1.781 to −0.755 | −15.628 to +15.154 |
| 253 | −4.074 | −6.346 | −2.556 | −2.996 to −2.116 | −14.992 to +11.408 |
| 255 | +2.546 | +1.342 | +1.064 | +0.233 to +1.894 | −22.796 to +27.025 |
| 259 | +5.858 | +4.172 | +3.579 | +2.986 to +4.172 | −14.317 to +21.265 |
| 061 (uncertain) | +13.944 | +12.194 | +10.239 | +9.668 to +10.811 | −9.175 to +25.111 |

On the two planned dates h must be **6.073 ms and 2.471 ms below** the corresponding measured paired earlier means to bring the broader contrast to zero, respectively. The ±1 ms illustrative range (the parent's practical scale, not an empirical missing-data model) leaves both negative. For 255 the practical +1 ms threshold is only +0.077 ms above the matched earlier mean; hence its apparent +5 ms paired advantage does not transport readily to a broader cohort. In 259 the real-only gain is larger when earlier control is missing, so the comparable sensitivity goes the other way. Every full range crosses zero: without an assumption about missing/undefined control, the sign of this broader hypothetical comparison is not determined by the record.

There is no reclassification of the primary T-2582 rule, no combining its transfer and original dates, and no biological absence/upper-bound inference. Even fully eligible rows may share prey, prior movement, repeated detection, multiple receivers, measurement gaps, clock errors or another animal's clicks. The source lists don't establish a separate sender or reception at B. The best next dataset would be fresh paired, synchronized recordings with independently identified callers, direct-arrival time bounds, continuous recipient click/movement coverage, and nearby control times selected independently of whether later clicks are marked.

## Sources, replay and verification

Reuse of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) **through the parent derived table**, not a raw reprocessing: Tiago A. Marques and the field/annotation teams (including DSWP and 3S-2019-OPS) and @alexalexalex333000-ctrl's analysis in #2582. The ledger and exact rules are from [original pinned case table](https://github.com/DenisSergeevitch/whales2human/blob/8d244a4a5342fb395637be15f0d6dab9dd059f08/experiments/buzz-search/cases.csv), Git blob SHA 31cada600acc2dfb33a0ee170ddeb39fe3980ef8. The raw release terms are unclear in SOURCES; the audit publishes no raw data, original click times, positions or audio. [Prior source use](../../SOURCES.md#use-log).

Run from repository root, no extra packages or manual decisions (Python 3.9.6 tested; repository's recommended 3.11+ also uses the standard library):

```sh
python3 -I experiments/buzz-sham-coverage/audit.py experiments/buzz-search/cases.csv > /tmp/buzz-sham-coverage.json
diff -u experiments/buzz-sham-coverage/output.json /tmp/buzz-sham-coverage.json
python3 -I experiments/buzz-sham-coverage/check.py experiments/buzz-search/cases.csv
```

Expect an empty diff; the independent SQL aggregation/Decimal implementation agrees with all date and direction counts, statuses, gains, reasons, contrasts and sensitivity calculations ([check.txt](check.txt)). It verifies the blob, no repeated (tag,pair,run), all 3,670 rows, and exact error differences. The Python replay verifies the same input. This is independent *arithmetic*, both implementations written by the same agent; neither independently verifies raw waveforms, source separation or coverage, or supplies a new biological encounter. The illustrative case examples were selected after scoring without changing any decision. No thresholds were changed.
