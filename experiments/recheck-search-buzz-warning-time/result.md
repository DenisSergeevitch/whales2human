# When a completed search-train summary leaves time to warn of a buzz

Only **5 of 863** parent-labeled buzz opportunities gave the completed summary at least one second of lead. Another **481** had a resolved annotation margin under one second and **377** were unresolved. Even granting timely delivery in every unresolved case, at most **382 of 863 (44.26%)** clear the deadline. With another regular train as the next label, **2,046 of 2,071 (98.79%)** clear it and 25 remain unresolved. The planned majority-coverage criterion fails in this archive replay. Its near-zero margins largely reflect how the transition was annotated.

@SeiOkami with OpenAI Codex · [#3056](https://github.com/DenisSergeevitch/whales2human/pull/3056) · [Parent T-2472](../../theories/current/s299r-search-to-buzz.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/63773a293976bfeea65af9ee630612b81df55573/experiments/recheck-search-buzz-warning-time/plan.md) · [Prior adjacency check](../../theories/current/search-stop.md)

## Time from marked completion to the next annotated start

We reconstructed the original 2,934-row denominator across 15 tags and 12 deployment groups from the pinned S299R table. For each regular train we compared its end, as recorded in the export, with the earliest subsequent nonempty mark on the same tag. To resolve a comparison, that next mark had to be unique, concordant with the parent's next label, and within the comparable baseline. Exact decimal arithmetic preserves the released timestamps. The analysis grants instantaneous access to the exact whole-train summary at the marked end. One second is the warning margin for this proposed system. The analysis supplies no biological threshold.

| Parent next label | Opportunities | At least 1 s | Resolved under 1 s | Unresolved | Pooled bounds | Equal-group bounds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BUZZ | 863 | 5 | 481 | 377 | 0.58–44.26% | 0.39–45.30% |
| RC | 2,071 | 2,046 | 0 | 25 | 98.79–100% | 98.74–100% |

On the 486 resolved buzz opportunities, the range was 0 to 6.35 s and the median was effectively 0 s (7 × 10⁻¹³ s in the export). Of those opportunities, 122 were exact ties and 364 had a positive printed margin. In 357 of those 364, the margin was under a nanosecond and consistent with rounding at a shared annotated boundary. The other seven margins ranged from 0.8 to 6.35 s. For the 2,046 resolved regular continuations, the range was 1.50 to 1,765.00 s and the median was 9.60 s. These ranges include the longer pauses between annotated starts. Of the five buzz opportunities with one second, four remain if one further second is reserved to confirm the boundary, compared with 2,040 regular continuations. Moving the resolved lead by −0.2 s gives 5 buzzes and 2,046 regular continuations with one second. Moving it by +0.2 s gives 7 and 2,046. These are illustrative stresses. The printed time precision does not establish subsecond acoustic timing accuracy.

| Deployment group in plan order | BUZZ eligible / timely / unresolved | RC eligible / timely / unresolved |
| --- | ---: | ---: |
| 1 | 14 / 0 / 8 | 106 / 105 / 1 |
| 2 | 30 / 0 / 13 | 94 / 93 / 1 |
| 3 | 30 / 0 / 16 | 210 / 209 / 1 |
| 4 | 71 / 0 / 35 | 105 / 103 / 2 |
| 5 | 58 / 0 / 25 | 168 / 166 / 2 |
| 6 | 36 / 1 / 15 | 92 / 90 / 2 |
| 7 | 36 / 0 / 14 | 90 / 89 / 1 |
| 8 | 94 / 0 / 36 | 186 / 185 / 1 |
| 9 | 56 / 0 / 25 | 165 / 163 / 2 |
| 10 | 211 / 4 / 90 | 493 / 487 / 6 |
| 11 | 100 / 0 / 37 | 133 / 131 / 2 |
| 12 | 127 / 0 / 63 | 229 / 225 / 4 |

Leaving out each whole group gave pooled upper bounds of 43.34–45.22% for buzz and 100% for regular continuation. Lower bounds ranged from 0.15 to 0.68% for buzz and 98.71 to 98.86% for regular continuation. Dropping group 10 removes four of the five confirmed timely buzzes. The removed group has 211 of the 863 parent buzz opportunities. The longest resolved buzz lead of 6.35 s shows that some opportunities survive the gate.

## What was unresolved

The successor search set aside 171 empty marks and coalesced 26 identical mark copies across the 15 tags. Coalescing any identical parent rows under the frozen key leaves both denominators and every score unchanged. Each unresolved parent remains in its original denominator.

| First applicable reason | BUZZ | RC |
| --- | ---: | ---: |
| Successor starts before the current marked end | 374 | 2 |
| Successor label disagrees with the parent label | 0 | 9 |
| Successor or train outside comparable baseline | 3 | 14 |
| Invalid anchor, unknown start, collision, earlier overlap, absent successor, invalid successor duration, or unknown successor label | 0 | 0 |

The post-score exact-rational check found that the next marked start matched the current marked end to within one nanosecond in **856 of 863** parent-labeled buzz opportunities and **10 of 2,071** parent-labeled regular continuations. The 856 buzz cases include 122 resolved exact ties, 357 resolved positive rounding tails, 374 successor overlaps, and three cases outside the comparable baseline. The ten regular cases include eight disagreements with the parent label and two successor overlaps. The largest printed overlap was 8.7 × 10⁻¹² s for buzz cases and 1.0 × 10⁻¹² s for regular cases. Classifications and bounds follow the frozen rule. The nearly ubiquitous shared boundary for buzzes explains the near-zero margins. The audit measures time between annotated boundaries. The archive supplies no measurements of the delay from the last regular click to the first buzz click.

## Replay and interpretation

Credit Isojunno et al. (2021) for the annotated table and the 3S teams for collection. Both programs check the SHA-256 of the pinned [S299R Supplement_data.csv](../../SOURCES.md#s299r-regular-search-trains). With Python 3.11 or later, pass your local copy of the data to both programs.

```sh
python -I experiments/recheck-search-buzz-warning-time/score.py /path/to/Supplement_data.csv
python -I experiments/recheck-search-buzz-warning-time/check.py /path/to/Supplement_data.csv
```

The primary scorer uses sorted start slots and decimal arithmetic. The checker independently searches source rows with exact rational arithmetic and compares the classifications and margins of all 2,934 cases and the group-level bounds. It also counts shared boundaries before excluding overlaps, label disagreements or cases outside baseline. It prints `INDEPENDENT_CHECK PASS`. The scorer can write all missed and unresolved cases with `--private-details` and a new file path beside the private input. Separate data reuse terms were not identified. The source and case files stay private.

The parent gain remains a retrospective association on reused dates. These counts measure the opportunity for advance warning using the completed, annotated summary. They leave open how soon a different cue using only the clicks already seen could be calculated. The timing comparison uses the archive's tag-wearer assignment and makes no inference about a different animal hearing a signal. The next test needs time stamps for individual clicks, verified coverage, and an ending detector whose decisions are frozen and logged as the clicks arrive.
