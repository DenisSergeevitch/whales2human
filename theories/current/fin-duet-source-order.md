# T-3224 · Two fin-whale sources and the order of the next note

At Kauai, a note in the [T-2754](../failed/fin-duet.md) table can be located kilometres from the preceding note on a second track. If both marks are direct localizations with bounded errors, one source cannot move between those positions in time. Even with that spatial evidence, the next listed note can be hard to place before or after the sound would arrive.

@SeiOkami with OpenAI Codex · [#3224](https://github.com/DenisSergeevitch/whales2human/pull/3224) · [frozen plan](../../experiments/recheck-fin-duet-prefix/plan.md) · conditional audit of reused encounters.

## What the two checks found

We recovered all 9,803 historical cases on 46 UTC dates. On those already scored directed pair-days, choosing the cue from earlier localizations and the receiver's preceding rhythm yielded 4,626 opportunities across 96 track pairs and 44 date blocks. Track labels count all 4,626 as two sources. The spatial test retains all 4,626 at 0.5 km error per note and a movement allowance of 10 m/s, including all 4,025 after dropping the block with 601. This success follows from the eligibility rule. The stated error and movement allowances permit less than 1.42 km of separation, while eligibility requires at least 3 km. The result establishes what the geometry can exclude under those assumptions. It does not estimate localization accuracy.

On these same opportunities, a single distance and sound-speed estimate places 3,152 next notes after modelled arrival. Carrying position, depth, clock and sound-speed bounds leaves 2,370 strictly after, 138 strictly before and 1,052 overlapping the arrival interval. The remaining 1,066 lack a next note within the guaranteed follow-up window. The bounded calculation removes 782 of the 3,152 nominal after cases (24.8%). Counting the unresolved cases in the denominator, the lower and upper fractions compatible with an after-arrival next note are 2,370/4,626 (51.2%) and 4,488/4,626 (97.0%). A strictly before case excludes an immediate response to that particular candidate note under the direct-path model.

| Allowance changed from the planned main scenario | Two-source witnesses | Strictly before | Strictly after | Point-clock after on witnessed cases |
| --- | ---: | ---: | ---: | ---: |
| None | 4,626 | 138 | 2,370 | 3,152 |
| 0.05 km horizontal error per note | 4,626 | 168 | 2,547 | 3,152 |
| 2 km horizontal error per note | 3,276 | 74 | 1,263 | 2,154 |
| 5 km horizontal error per note | 822 | 24 | 64 | 383 |
| 2 s clock error per note | 3,828 | 65 | 1,390 | 2,543 |

At 2 km error per note, the witness share is 70.8% pooled and 77.6% across equally weighted blocks after removing the largest. At 5 km those shares fall to 17.8% and 35.0%. The smallest and median per-note error tolerances at 10 m/s were 1.36 and 2.45 km. The audit also reports the fixed motion and depth checks and counts by anonymized day and block. Those are descriptions of the scoped sample, since track IDs cannot establish independent animals or encounters.

## Remaining evidence

For the cue and preceding note, the spatial rule addresses a single moving **direct** emitter under the fixed error bounds. It leaves echo duplicates, localization failures and a track changing which whale it follows unresolved. The next note can occur after arrival by coincidence, through the receiver's own rhythm or because both whales share a situation. Missed notes can change the apparent order or create an incomplete follow-up. The table supplies no independently verified audibility or evidence that the listed next note came from the same receiver. The planned biological result from T-2754 remains undecided. These are fin whales, so the sperm-whale evidence bar is unchanged.

The next test needs synchronized detections on individual hydrophones or the recordings and calibrated localization errors. Those would test whether the direct marks belong to distinct whales, whether intervening notes were missed, and how strongly the order bounds depend on the assumed time of arrival.

## Replay

Use the checked [S2754F](../../SOURCES.md#s2754f-fin-whale-notes-off-kauai) CSV from Regina A. Guazzo. Python with NumPy is required for the scorer. The independent recount uses the standard library. Both check the input version and reconstruct the spent scope. The scorer checked all 4,626 eligible prefixes by replacing later receiver marks. The separate arithmetic and chronological recount agreed across all ten scenarios, including block summaries and all exclusion counts.

```sh
python -I experiments/recheck-fin-duet-prefix/score.py NOTES_CSV > score.json
python -I experiments/recheck-fin-duet-prefix/check.py NOTES_CSV --compare score.json
```

For a private case audit, pass `--private-cases CASES_CSV` to the scorer with a path outside the repository. The audit lists candidate rejection reasons, source record locators, next-note checks and the spatial witness for each opportunity. The public replay discloses aggregate results only.
