# About half of the pitch difference was present at the first buzz mark

**Inconclusive on which part is larger.** In 834 matched transitions, the extra nose-up shift relative to ordinary search was **5.962°**. Of that, **2.965°** was present at the first recorded pitch of the buzz and **2.998°** separated that first pitch from the buzz mean. The latter exceeded the former by just **0.033°** with the original day weights. The sign can reverse when one recording group is removed. This reproduces the aggregate effect in [#3529](https://github.com/DenisSergeevitch/whales2human/pull/3529) and leaves its timing open.

27 December 2026, T-3915 ([#3915](https://github.com/DenisSergeevitch/whales2human/pull/3915)), @antonakulov with OpenAI Codex. [Frozen plan](plan.md) in `bf4e793fba170d879071ddc8c1b7fd34ebdc617f`. [Open question](../../theories/current/s299r-buzz-opening-pitch.md). Exploratory Stage 3 audit of spent recordings. No new encounters or translation milestone.

## What the comparison measures

The 3S crews recorded Norwegian males. Isojunno et al. (2021) audited and processed the tag records in [S299R](../../SOURCES.md#s299r-regular-search-trains). A is a regular search train (RC). B is either a feeding buzz or another RC. For each buzz transition we used every eligible RC-to-RC comparison on that tag with A's mean vertical speed within 0.2 m/s and its final depth within 100 m, both strict. Each case gets one vote within tag regardless of control count. We followed the [parent matcher](https://github.com/DenisSergeevitch/whales2human/blob/11f88cb4059faafb499efa592c33428d333e0a4c/experiments/s299r-buzz-vertical-speed-asymmetry/posthoc_turn.py). The new measurement is B's first pitch.

Before matching, 917 buzz transitions on 15 tags gave a shift of +9.012° and a change of −0.195683 m/s in downward speed. After matching, the latter difference relative to controls was −0.181431 m/s. Pitch and vertical speed covary [on these tags](../../theories/failed/s299r-rc-pitch-vs-click-pace.md). They cannot supply two independent tests.

| Angle in degrees, equal deployment days | Buzz | Matched regular | Difference |
| --- | ---: | ---: | ---: |
| T, B mean minus A mean | +7.753 | +1.790 | +5.962 |
| E, B opening minus A mean | +2.119 | −0.846 | +2.965 |
| W, B mean minus B opening | +5.634 | +2.636 | +2.998 |
| P, A mean minus A opening, earlier control | +1.218 | +3.314 | −2.096 |

T equals E plus W before rounding. D equals W minus E. W exceeded its matched control on 460 transitions and fell below it on 374, with zero ties. The preceding contrast P had the opposite sign. Matching on speed and depth leaves the prior pitch trajectory unbalanced. Even a large W cannot by itself establish a new maneuver triggered by the buzz. The opening pitch may include filtering. E spans part of the preceding search and any gap. W measures the difference from the opening to a mean. It cannot tell us the pitch at the last click.

## Decision and sensitivity

The 12 deployment days reproduce the parent weights. For inference, 2016 days 134 through 136 share UTC dates across midnight. We averaged those day scores into one block and gave all ten blocks equal weight. The primary D was **+0.358°**, below the required +2°. Of 1,024 block sign assignments, **864** were at least as extreme in absolute value (two-sided p = 0.84375). Dropping 126 alone gave −0.814°. Dropping the largest day by case count, 186, gave +0.682°. Neither direction met the frozen decision. The data do not establish an equal split.

| Cumulative sample | Cases, tags, days, blocks | T | E | W | P | D | Two-sided tail for D | D after omitting one block |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Parent matching | 834, 15, 12, 10 | 6.001 | 2.822 | 3.179 | −1.804 | +0.358 | 864/1024 | −0.814 to +0.929 |
| Clean boundaries | 456, 14, 11, 9 | 5.278 | 2.166 | 3.112 | −2.209 | +0.946 | 362/512 | −0.479 to +1.500 |
| Similar durations and gaps | 210, 12, 10, 9 | 8.103 | 2.530 | 5.573 | −1.349 | +3.043 | 220/512 | +0.490 to +4.572 |
| Also restrict to seven tags with changing heading | 135, 7, 5, 5 | 10.400 | 6.710 | 3.691 | −0.598 | −3.019 | 12/32 | −5.284 to −1.477 |

Angles here are block-weighted degrees. The duration guard kept B durations within a factor of two and gaps within 10 seconds. The change of sample also changes which controls contribute. The last row was descriptive only. No heading values entered the calculation. The sign-flip test assumes symmetric, independent block signs. Reuse of animals or persistent conditions could link blocks. The tails concern D, not a test of whether T is positive.

## Where the cases went

The source has 9,391 rows, 41 extra rows at repeated tag times and 9,335 within-tag adjacent pairs after grouping starts. The replay uses the first listed record at each start. The clean rule keeps 39 disagreeing starts as barriers. The following exclusions are sequential.

| Exclusion or surviving label | Parent | Clean | Clean on seven tags |
| --- | ---: | ---: | ---: |
| Adjacent starts | 9,335 | 9,335 | 5,134 |
| Touching a conflicting start | 0 | 77 | 53 |
| Exposure or late start | 4,311 | 4,269 | 2,265 |
| Invalid duration | 11 | 11 | 2 |
| Late end | 0 | 2 | 2 |
| Labels or reliability | 2,015 | 1,989 | 1,030 |
| Missing required motion or opening | 0 | 0 | 0 |
| Gap outside rule | 185 | 579 | 345 |
| Eligible RC to buzz | 917 | 523 | 350 |
| Eligible RC to RC | 1,896 | 1,885 | 1,087 |

**Precision caveat.** After scoring, we counted how far below zero the excluded gaps fell. All 394 negative gaps at the clean gap screen were buzz transitions with printed overlaps shorter than a nanosecond. These are compatible with rounding at a shared boundary, as in the [earlier warning-time audit](../recheck-search-buzz-warning-time/result.md). The clean screen can discard a large fraction of nominally contiguous events for numerical reasons. We kept the original cutoff and all scores unchanged.

| Sample | Unmatched buzzes | Matched but below five per tag | Unique controls | Case-control links | Most uses of one control | Positive / negative W excess |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Parent | 83 | 0 | 1,466 | 12,919 | 36 | 460 / 374 |
| Clean | 63 | 4 | 1,259 | 6,784 | 20 | 259 / 197 |
| Similar windows | 310 | 3 | 339 | 1,193 | 12 | 121 / 89 |
| Seven tags | 215 | 0 | 256 | 934 | 12 | 71 / 64 |

## Deployment-day counterexamples

Only five of the twelve D values were positive. On 2016 day 126, W exceeded E by 10.903°. On day 135, E exceeded W by 8.280°. On 2017 day 180 even T was negative. Cases and reused controls cannot be counted as independent encounters.

| Group | Tags | Cases | T | E | W | P | D |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sw16_126 | 1 | 12 | +6.248 | −2.328 | +8.576 | −3.937 | +10.903 |
| sw16_130 | 1 | 36 | +2.791 | +2.767 | +0.024 | +1.866 | −2.743 |
| sw16_131 | 1 | 31 | +13.178 | +5.368 | +7.810 | −4.053 | +2.442 |
| sw16_134 | 2 | 54 | +2.264 | +2.745 | −0.480 | −7.261 | −3.225 |
| sw16_135 | 1 | 64 | +10.065 | +9.173 | +0.893 | +2.606 | −8.280 |
| sw16_136 | 1 | 35 | +4.984 | −0.879 | +5.863 | −6.013 | +6.742 |
| sw17_180 | 1 | 31 | −1.427 | +0.511 | −1.938 | −6.615 | −2.448 |
| sw17_182 | 2 | 91 | +4.700 | +0.774 | +3.926 | −7.044 | +3.153 |
| sw17_184 | 1 | 54 | +2.157 | +2.238 | −0.081 | +2.139 | −2.318 |
| sw17_186 | 2 | 206 | +3.764 | +3.162 | +0.602 | −0.713 | −2.561 |
| sw17_188 | 1 | 92 | +7.176 | +1.827 | +5.349 | +1.301 | +3.521 |
| sw17_191 | 1 | 128 | +15.649 | +10.217 | +5.432 | +2.576 | −4.785 |

## Replay from the original supplement

Use Python 3.12 or later, standard library. Set CSV to the external [Supplement_data.csv](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv) with SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`. No separate data license identified. No raw rows, coordinates or match lists are distributed.

```sh
E=experiments/s299r-buzz-opening-pitch
D=$(mktemp -d)
python3 -I -B "$E/analyze.py" "$CSV" > "$D/main.json"
python3 -I -B "$E/recount.py" "$CSV" > "$D/check.json"
cmp "$D/main.json" "$D/check.json"
python3 -I -B -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$D/main.json"
```

[Analysis](analyze.py) scans each tag and averages nested sets. [Recount](recount.py) independently reads columns, groups sorted starts, searches controls by depth and weights observations directly. The same agent wrote both. Both rejected an altered file. On Python 3.12, 3.14 and 3.15, all six JSON files matched byte for byte, SHA-256 `bd4e1cbf9aae475d3d216fec7d2ae2b816388d746e2a8e879a3582eb0334de24`.

The JSON lists T, E, W, P and downward speed change for raw buzzes. The day and block means list those five values for matched buzzes, controls and their differences, followed by D. Daily rows give cases, tags, the five differences and D. Control use gives unique controls, links and maximum reuse. Each sample includes hashes of sorted source-row links and exact case values with summed controls before averaging. The parent link digest is `b346e301873b5bb666595f1468b5e7d32a72568eb35790975aee1aa1370e24d0`. This checks the two calculations against one another. The public parent reports counts and means, not a reference hash of its case identities.

The remaining test needs continuous, independently timed pitch, pressure and audio across the switch on new dives, with a verified tag orientation and equal time windows around both kinds of transition. These summary rows cannot separate pre-existing turning, prey geometry, filtering or placement of the acoustic boundary. No listener or cause was tested.
