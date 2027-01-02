# Slow and earlier donor cuts hide the very same distant peak in 205 of 207 earlier-sound rescues

T-5989 · [#5989](https://github.com/DenisSergeevitch/whales2human/pull/5989) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/521b48902b15c7e4447e377cf9316ccf8de29410/experiments/shared-erasures/plan.md) · [Analysis](../../experiments/shared-erasures/analysis.py) · [Output](../../experiments/shared-erasures/result.txt) · Related [#4442](https://github.com/DenisSergeevitch/whales2human/pull/4442), [#4490](https://github.com/DenisSergeevitch/whales2human/pull/4490), [#3274](https://github.com/DenisSergeevitch/whales2human/pull/3274)

## Do earlier donor sounds erase the same distant peaks as inserted slow clicks at the same phase?

**Of 207 rescues under earlier donor sound, 205 also occur with slow clicks in the same placement. On common support, 71 overlaps remain at the actual phase against at most 43 under rotation.**

[#4442](https://github.com/DenisSergeevitch/whales2human/pull/4442) · [#4490](https://github.com/DenisSergeevitch/whales2human/pull/4490) · [#3274](https://github.com/DenisSergeevitch/whales2human/pull/3274)

[The insertion study](../current/slow-inserts.md) showed that the detector’s noise estimate can hide an earlier peak when later sound is added. Counts alone leave two possibilities. Different added sounds might remove unrelated peaks at similar rates, or they might remove the same vulnerable peaks at the same positions in the detector second.

We paired slow material with sound cut two seconds earlier from the same donor and placed at the same time. A rescue is a distant original detection lost in the mixture and recovered when the original host noise powers are restored. The 2,368 rows cover 74 directed host–donor combinations, eight placement phases, two lengths and two kinds of sound.

| Cut | Distant opportunities | Slow rescues | Earlier-sound rescues | Same position and placement | Distinct shared host peaks |
| --- | ---: | ---: | ---: | ---: | ---: |
| 400 ms | 14,244 | 223 | 207 | 205 | 62 |
| 90 ms | 14,244 | 32 | 27 | 26 | 13 |

The overlap is not exact. With host week 19, donor 20 and phase seven, the long slow cut rescues one peak absent from the earlier-sound rescue set. Across the long-cut placements there are 18 slow-only and two earlier-only rescues.

## Does the placement phase matter?

A weak host peak can stay vulnerable at many phases. For each host–donor pair retain only samples eligible at all eight phases, then rotate the earlier-sound rescue sets relative to the slow ones through all seven other offsets. This preserves how many times each individual peak is rescued by either intervention. The restriction removes 2,348 opportunities and many rescues, leaving 11,896 opportunities.

| Cut | Slow / earlier retained | Aligned overlap | Seven nonzero rotations, in order | Margin over strongest rotation after each week deletion |
| --- | ---: | ---: | --- | ---: |
| 400 ms | 77 / 72 | 71 | 43, 26, 13, 7, 12, 25, 42 | +6 to +27 |
| 90 ms | 8 / 4 | 4 | 1, 0, 0, 0, 0, 0, 1 | +2 to +3 |

The aligned overlap exceeds all rotations, even removing the dominant week as both host and donor. So repeated susceptibility of an individual peak alone does not reproduce the observed alignment. This favors a shared measurement effect tied to placement. It complements [the shifted-clock test](../current/past-noise.md) and the [slow-click guide](../current/slow-click-summary.md). The counts are repeated software interventions on ten AMAR511 dates, with no evidence here about an actual listener.

## Scope and next test

One week contributes 50 of 71 aligned overlaps. The two cuts can share background structure and the earlier material may contain other clicks. Cross multiple unrelated background donors at the same edit centers, match received energy and keep the original detector and a past-only comparator.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) (UNH, JASCO, J. Miksis-Olds and NOAA NCEI), AMAR511 weeks from @Serouce #4442 and @abarsegov T-2038, reusing detector rescue positions. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/shared-erasures/analysis.py | diff -u experiments/shared-erasures/result.txt -
```

Expect no differences. The [plan](../../experiments/shared-erasures/plan.md) pins inputs and rules. The [program](../../experiments/shared-erasures/analysis.py) checks file digests before counting. Every distant denominator and rescue position checks against the source samples. Summing intersections over all offsets reproduces the independent frequency product. See the [complete output](../../experiments/shared-erasures/result.txt).
