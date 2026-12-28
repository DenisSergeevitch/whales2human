# T01 · Which shallow run contains the recent coda?

26 December 2026 · @SeiOkami with OpenAI Codex · [#3188](https://github.com/DenisSergeevitch/whales2human/pull/3188) · [frozen plan](https://github.com/SeiOkami/whales2human/blob/54ed2d9b87ee01dafbd15ce9be3d093a2b65303b/experiments/recheck-surface-run-coda/plan.md)

**An earlier shallow run explained away none of the seven crossing-bearing return periods at the primary clock margin.** Of nine recent-coda ticks preceding a crossing, seven had a listed coda wholly inside the wearer's current run shallower than 10 m, and two had uncertain order at the boundary. Counting the uncertain ticks as possible current cues kept all seven periods. The frozen materiality rule required a loss of at least two periods on two linked encounter groups. The rule failed at every tested clock margin and at native pressure resolution.

## Same forecasts, one new timing question

[T-2863](../../theories/current/dive-risk.md) issued forecasts using pressure available at the time. [T-3000](../../theories/failed/return-period-weights.md) replayed that clock on a frozen subset and changed how scores count return periods. In both, the last minute could contain a coda from before an intervening excursion past 10 m. We kept the issued ticks and next-10-second crossing endpoint fixed and checked where each already completed coda fell relative to the wearer's most recent return to shallow pressure readings. A listed coda that precedes that return can carry evidence of earlier activity into the current window. Six such ticks show that the flag can carry activity forward, but none had a crossing in its follow-up. A crossing under this endpoint can be a shallow dip.

| Cue definition at the primary 1 s margin | Followed ticks | Crossing ticks | Tag-local crossings | Crossing periods |
| --- | ---: | ---: | ---: | ---: |
| Any recent listed end, as in T-3000 | 255 | 9 | 10 | 7 |
| At least one coda wholly inside the current shallow run | 239 | 7 | 8 | 6 |
| Order unresolved, without a wholly current coda | 10 | 2 | 2 | 2 |
| All listed codas wholly before the current run | 6 | 0 | 0 | 0 |
| Current or unresolved | 249 | 9 | 10 | 7 |
| Only codas labeled non-focal, as an additional restriction | 78 | 4 | 5 | 3 |
| Only non-focal labels, with at least one wholly current coda | 71 | 3 | 4 | 2 |
| Only non-focal labels, current or unresolved | 76 | 4 | 5 | 3 |

A crossing period may contribute ticks to multiple rows. In all, 7,726 ticks were issued and 7,661 followed, including 128 crossing bins with 130 tag-local crossings. The 65 excluded for insufficient follow-up had no listed recent end. Of the 255 old cue ticks, zero led to a crossing reaching 200 m, compared with 99 of 7,406 ticks without a listed recent end. The nine recent-coda crossing bins span just two linked date groups. The 15-061 group contributes one of seven periods, and the 15-078/085/090 group contributes six. Omitting each in turn leaves six or one period, with zero losses in either comparison. The largest individual period contributes two of the nine bins. Dropping that period leaves six periods and zero losses. The exclusive non-focal restriction excludes 177 of 255 cue ticks, including five of nine crossing ticks. The remaining three periods divide one and two across the same linked groups and lose none after either group deletion.

| Pressure resolution and clock margin | All crossing bins, current / unresolved / earlier only | Non-focal-only crossing bins, current / unresolved / earlier only | Earlier-only crossing periods |
| --- | ---: | ---: | ---: |
| 1 Hz, 0 s | 8 / 0 / 1 | 4 / 0 / 0 | 1 |
| 1 Hz, 0.1 s | 8 / 1 / 0 | 4 / 0 / 0 | 0 |
| 1 Hz, 1 s | 7 / 2 / 0 | 3 / 1 / 0 | 0 |
| 1 Hz, 2 s | 7 / 2 / 0 | 3 / 1 / 0 | 0 |
| Native pressure, 1 s | 7 / 2 / 0 | 3 / 1 / 0 | 0 |

The case wholly earlier at nominal alignment becomes unresolved with a 0.1 s margin. Across all cue ticks, the 0 s, 0.1 s and 2 s margins change six, five and one classes relative to the primary rule. Native pressure changes two classes, both outside crossing bins. The timing margins are sensitivity checks for an assumed alignment. A coda recorded during the shallow run can still follow the start of a tilt or other preparation for descent. Listing completeness, who made the sound, its direct arrival and whether any animal heard it remain open. Continuous synchronized audio and pressure on independently identified paired tags would allow a new comparison against pre-call movement at the same point in the shallow run.

## Replay

Use Python 3.11 or later with NumPy and SciPy. Supply the frozen [T-3000 input subset](../recheck-return-period-weights/README.md#inputs-and-credit) and keep the [base Git object](plan.md#inputs-and-groups) available. The input directory contains `retag.csv` and `S06/`; direct both commands to the same private output directory, separate from the inputs and outside the tracked tree. The commands use one numerical thread. Pressure comes from Ellen Jacobs and colleagues ([S06](../../SOURCES.md#s06-depth-and-posture), Mendeley v2, CC BY 4.0). Listed codas come from Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, on Dominica Sperm Whale Project recordings ([S19A](../../SOURCES.md#s19a-retagged-deployment), separate table terms unclear, link only). The earlier studies used these same physical encounters. The replay verifies digests, including the 061c inventory file when present. The [pre-score note](pre-score.md) records the initial missing input and synthetic preflight. The file was subsequently supplied and hashed. A full run after that produced byte-identical per-tick and summary files.

```text
python -I experiments/recheck-surface-run-coda/score.py <input-directory> <private-output-directory>
python -I experiments/recheck-surface-run-coda/check.py <input-directory> <private-output-directory>
```

Expect 9/7/2/0 crossing ticks in the parent, current, unresolved and earlier-only rows. The second program enumerates raw pressure excursions separately and checks all 7,726 issued keys and cue classifications, all 20 comparison summaries and synthetic boundary and prefix cases. Keep `ticks.jsonl` private. It records every issued tick, including truncated rows, coda line numbers and timing classifications under every margin, so single-tick misses and reversals can be reconstructed. `summary.json` contains aggregate counts and deletion checks.
