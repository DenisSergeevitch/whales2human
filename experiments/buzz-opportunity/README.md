# Replay the comparison of buzz starts

[T-4291 follow-up](../../theories/failed/buzz-opportunity.md) · [#4606](https://github.com/DenisSergeevitch/whales2human/pull/4606)
· [Original study](../../theories/current/buzz-wait.md)
· [Plan before scoring](https://github.com/gdjjsi728-afk/whales2human/blob/693636e280cd86bb2f70334f2e1340bbc23a9810/experiments/buzz-opportunity/plan.md)
· [Later checks](https://github.com/gdjjsi728-afk/whales2human/blob/3aee387f48c8b502c662cbe8a868d41d843f9134/experiments/buzz-opportunity/stress-plan.md)

Use Python 3.11+ with its standard library. Save
[experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1)
in a directory **outside** this tree and set `D` to that directory.
From the repository root run

```sh
python3 -IB experiments/buzz-opportunity/audit.py "$D/experiment_clean.RData" "$D/issues.csv"
python3 -IB experiments/buzz-opportunity/stress.py "$D/experiment_clean.RData"
python3 -IB experiments/buzz-opportunity/check.py "$D/experiment_clean.RData" "$D/issues.csv"
```

[Expected output](output.txt) in that order, separated by blank lines.
The CSV is regenerated locally. The scripts use the [primitive reader](../buzz-wait/archive.py)
from #4291. It checks both SHA-256 values in the [plan](plan.md),
then reads fixed columns without executing R code. No manual annotation.
For the parent replay, including the original cutoff check, follow
[these commands](../buzz-wait/README.md). We reproduced all 65 lines
of [its output](../buzz-wait/output.txt) and the separate counts 725, 82, 69.

## Which records entered?

All views are previously studied. Minute counts below are usable / total
after requiring an audited minute before the first sonar or nonbaseline
minute. Start at the first row for B. Keep adjacent days in one encounter.
A usable minute by itself cannot establish joint coverage.

| Norwegian encounter | Tags and minutes | Recent cues / eligible issues | Matched |
| --- | --- | ---: | ---: |
| 18 Jul 2005 | 199a 0/1055, 199b 0/799, 199c 0/772 | 0/0 | 0 |
| 1 Jul 2017 | 182a 272/1208, 182b 281/752 | 26/208 | 14 |
| 5 Jul 2017 | 186a 811/1004, 186b 269/828 | 55/212 | 18 |
| 1–2 Sep 2019 | 244a 93/1890, 245a 196/748, no usable overlap | 0/0 | 0 |
| 12 Sep 2019 | 255b 0/1036, 255c 421/491 | 0/0 | 0 |
| 16 Sep 2019 | 259a 346/346, 259b 734/1298 | 99/305 | 50 |

Of 24,454 candidate times, 23,729 failed history or coverage conditions
before issue. Of 180 cues, 98 lacked an earlier match. No matched
window lost follow-up. For the forward check four unmatched no-cue times
on 186 lacked follow-up. We scored 55 starts in 180 cue windows and
148 in 541 other windows. These raw rates do not adjust for activity.

## Check the arithmetic

[Audit](audit.py) keeps the original [matcher](../buzz-wait/score.py).
In `issues.csv`, issue and control times are seconds from B's first minute.
A blank wait means missing coverage, 30000 means no marked start in the
window. For each of the 82 rows with a control, compare both waits in ms
with the same strict upper bound `limit_ms`. Sum the two indicators
separately. The 1,027.97 seconds left of 2,460 per side are an upper
bound on comparable time under two rules. Empty windows contribute no
start to either side. The [full derivation](plan.md#decision-and-attempts-to-break-it)
uses the age at the earlier time and the separation, without looking up
the actual later age to choose the cutoff.

For the forward test each CSV row gives the two cue flags, count of
prior comparable windows n and number with starts k. Square the
difference between each forecast (`pooled`, `now`, `old`) and the
indicator of a wait below 30000, skipping blanks. Average within date,
then over dates. No future outcome controls issue or the probabilities.
Forecasts at neighbouring times share histories.

[Stress](stress.py) prints the first constraint that rejects each
of 13 starts. `last_end_ms` is the latest compatible end relative to
the earlier issue. A negative value rules out even a start at zero.
`copy` means the hypothetical placement would fail the screen.
The script also repeats the forward test across the 151 clock settings.

[Independent check](check.py) shares the source reader only. It clips
labels to each prefix, rebuilds eligibility, matches and waits, and
recalculates the three forecasts with rational arithmetic. It inserts
1 ms marks around the boundary and then the observed intervals into
the earlier history. Expect `725 82 20 17 19 14`. Codex wrote both
calculations. Agreement checks implementation on the same recordings.

## Credit

Alec Burslem, Patrick Miller and Saana Isojunno, [OSF g698z](https://doi.org/10.17605/osf.io/g698z)
(2025 project, 2026 v1 file), and the 3S field and acoustic audit teams
for recording and labelling. The [S2648R ledger](../../SOURCES.md#s2648r-norwegian-sound-intervals)
lists the [article](https://doi.org/10.1002/eap.70382) and @codeproger's
[T-3847 sonar flags](../tagged-course/norway/headings.csv.gz). We adapted
the minute and event annotations into matched counts, relative timing
examples and forecast scores under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The grouping follows [T-3404](../paired-effort-plan.md) via #4291.
No new audio or deployment reports were acquired.
