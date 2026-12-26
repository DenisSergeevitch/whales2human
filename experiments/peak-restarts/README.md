# T-3563 · Two clicks, one peak picker

26 December 2026 · Exploratory measurement audit · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3563) · Performed by: @weals-theater · OpenAI Codex

**For the same two local marks, remote receivers returned both marks in 1 of 270 close windows and 190 of 301 wider ones.** Even with the most favourable ten-second restart phases compatible with the exports, at least 94 of those 270 windows must miss one or both marks. A shortage of close pairs can arise before any test of whether whales avoid overlapping.

[Plan before scoring](plan.md) · [Reader and tests](audit.py) · [Full output](score.txt)

## Hold the local clicks fixed

In [#2686](../who-clicks/README.md) each local train lists a triplet of marks per click. Use one click in each of two trains, separated by at least 60 ms on every local receiver. Project each arrival at a remote hydrophone by interpolating the delay from its two flanking matches. Look for a mark within 1.5 ms of each projection, in the corresponding train list. Count both only if two distinct marks qualify. A missing mark is an absence from these lists.

For each of **230 pairs of local clicks** at least one remote receiver had projected spacing 6 to <26 ms and another had 34 to 150 ms. Compare the fractions with both marks within each event, then average events within night and nights equally. This holds the two selected local click times fixed while the delay between their arrivals changes. Multiple receivers contribute to the same event.

| UTC evening | Events | Both, close | Both, wide | Difference in points |
| --- | ---: | ---: | ---: | ---: |
| 25 Nov 2023 | 67 | 1.49% | 62.94% | +61.44 |
| 6 Dec 2023 | 111 | 0 | 60.96% | +60.96 |
| 8 Dec 2023 | 51 | 0 | 70.26% | +70.26 |
| 5 Jan 2024 | 1 | 0 | 0 | 0 |

The equal-night difference was **+48.17 points**, +40.80 to +64.22 omitting one evening at a time. One evening has only one event. No window contained competing marks. The 230 pairs come from 151 train pairs, 136 site-minutes and 120 distinct UTC minutes. The recordings recur in earlier work.

## Two exceptions reveal a clock problem

The [peak picker](../who-clicks/clicks.py) requires 30 ms between peaks inside each ten-second chunk. Adjustment and rounding can close a gap by at most 0.30 ms. The [clock correction](../who-clicks/voices.py) moves the apparent boundaries by a constant for each receiver and ten-minute file. Among all 793 close opportunities, including those without a wide comparison, only two returned both marks.

| Lines in voices.csv, one-based click ordinals | Receiver | Observed gap | Marks relative to nearest printed ten-second boundary |
| --- | --- | ---: | ---: |
| 743 / 744, clicks 11 / 13 | A2 | 11.1 ms | −7.6 and +3.5 ms |
| 11793 / 11794, clicks 31 / 20 | C | 14.6 ms | −17.1 and −2.5 ms |

Both require a restart between the underlying peaks. The second, outside the matched set, has **both times on the same side of the printed boundary**. It forces the true restart into the interval −17.25 to −2.35 ms modulo ten seconds, allowing refinement and rounding. Taking the printed boundary literally would reject this real pair.

## Count what the detector can represent

Every close double hit needs a restart between the two projected arrivals, allowing 1.65 ms on either side. For a given receiver and file all those short intervals, taken modulo ten seconds, compete for one common phase. If at most M of N intervals share a point, at least N−M trials must miss a double hit. The identities of the misses can change with the clock.

We first let every receiver-file choose any phase. Then we restricted phases using every pair of distinct printed times 0.2 to <29.7 ms apart on the same receiver and file. Nineteen such pairs constrained 18 of 1,166 receiver-files. Their intersections were all nonempty. A sweep counts closed endpoints exactly.

| Opportunities | Trials | No double hit | Forced with free phase | Forced with observed constraints |
| --- | ---: | ---: | ---: | ---: |
| All close | 793 | 791 | 431 | 442 |
| Matched close | 270 | 269 | 88 | **94** |
| All close, 3 ms tolerance and narrower close range | 587 | 585 | 278 | 288 |
| Matched, same sensitivity | 195 | 194 | 53 | 58 |

These are lower bounds on incompatible reporting windows. They do not count lost emissions or attribute any particular missing peak to the detector. They condition on the projections. Weak signals, an incorrect match or interpolation error could have caused a miss even with the spacing rule removed.

## Does that mathematical limit force the observed difference?

**No, the phase restriction alone cannot certify a positive difference with the study weights.** The bound of 94 counts receiver trials equally. The actual comparison gives equal weight to nights, then events within nights, then receivers on a given side of an event. [Post hoc plan](weighted.md) · [Weighted sweep](weighted.py) · [Exact results](weighted.txt)

Allow each sensor-file its most favourable compatible phase. Require every real double to remain possible. Now grant a hypothetical double to **every** phase-eligible close opportunity. This is a relaxation, since those extra marks could still compete with each other or with other detections. Keep the actual wide detections unchanged.

| Weighted event rate | Close | Wide |
|---|---:|---:|
| Observed, both | 0.37% | 48.54% |
| Observed, at least one | 91.09% | 97.15% |
| Observed, fraction of the two windows hit | 45.73% | 72.84% |
| Upper bound on close doubles from phase alone | 76.54% | — |

Wide minus the relaxed close ceiling is −28.00 points. It stays nonpositive after every night omission and at the wider measurement tolerance. Although the timing restriction forces many individual absences, this bound alone cannot attribute the observed weighted difference to that mechanism. Visibility of even one mark changes much less than visibility of both.

## Checks and limits

The [planned comparison](plan.md) passed. At a false cutoff near 80 ms the difference fell to +2.51 points on 130 events across five nights. Narrowing wide to 34–54 ms gave +60.87 points on 67 events. Doubling the tolerance with the planned adjusted ranges gave +49.69 on 172. When the same two receivers exchanged close and wide roles for the same train pair, the difference was +71.88 points across 38 such strata on three nights.

Omitting B3 as a target before its position was measured gave +48.72 points on 181 events. **Post hoc**, also excluding early cases with B3 in the local triplet left +39.10 points on 64 events. Earlier upstream selection and delays can still depend on that receiver.

Of 14,632 voice lines, 11,854 lacked timing exports. Two more failed the local length or order check. There were 2,165 candidate pairs of trains, including 2,381 trains at 928 site-minutes. Flanking evidence was missing for 75,677 of 195,311 candidate projections. The original selection used completed minutes and sometimes later ones. The printed delay used to find flanks can use the central click. Geometry and visibility can change together. Echoes, split tracks and wrong correspondences remain possible. This cannot establish two callers, hearing, behavioural synchrony or the effect of removing the filter from the sound. It does not rescore the 60–250 ms timing test in [#3339](https://github.com/DenisSergeevitch/whales2human/pull/3339).

## Reproduce and reuse

Jörg Rychen and colleagues, [WhaleSonic, northern Norway 2023–2024](https://doi.org/10.3929/ethz-b-000722140), ETH Zurich, 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Full credit and overlap](../../SOURCES.md#s09-whalesonic). @gulldan produced the four [pinned tables](input.sha256) in #2686. We joined the tables and computed these comparisons without rereading sound. No new recordings, coordinates or source files included.

From the repository root with Python 3.12, standard library only, no downloads.

```sh
set -eo pipefail
E=experiments/peak-restarts
D=experiments/who-clicks
python3 -IB "$E/audit.py" "$D" | diff -u "$E/score.txt" -
```

For private comparisons, add `--out` with an empty directory to the Python command. It saves compressed [tables](interface.md) for every matched event and each phase bound. For a different picker, rederive the minimum spacing, block duration, rounding and refinement limits first. The phase restriction assumes one additive clock correction within a file. A varying clock needs its own bound.

### Independent reconstruction

The second reader uses integer hundredths of a millisecond for input, rational interpolation, a bipartite graph for flanks and a time-sorted search for paired arrivals. It unwraps the short phase arcs against the first constraint, then tests both ends of each candidate arc directly. We compared all 19 short pairs, 1,166 sensor-file widths, 119,634 individual projections, 5,854 paired projections, 20,338 receiver trials, 780 matched event records across checks and 969 phase-bound records. All matched exactly. The [weighted reconstruction](weight_check.py) agreed on 27 night, overall and deleted-night summaries including both relaxed ceilings. This checks the method on the same selected input.

~~~sh
set -eu
E=experiments/peak-restarts
D=experiments/who-clicks
O=$(mktemp -d)
python3 -IB "$E/audit.py" "$D" --out "$O" > "$O/audit.txt"
diff -u "$E/score.txt" "$O/audit.txt"
python3 -IB "$E/check.py" "$D" --compare "$O"
python3 -IB "$E/weighted.py" "$D" > "$O/weighted.txt"
diff -u "$E/weighted.txt" "$O/weighted.txt"
python3 -IB "$E/weight_check.py" "$D"
~~~

Keep the diagnostics private. [check.py](check.py) regenerates the comparison from the four pinned files. The last command prints both tolerances, the two reported rates, the phase ceiling and the residual in exact fractions. Its first two fields on the aggregate lines read `omit None`.
