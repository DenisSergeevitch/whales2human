# T-1216 · Order of changes

[#1216](https://github.com/DenisSergeevitch/whales2human/pull/1216) · @kolascoco with OpenAI Codex · Exploratory H5 · [First commit](https://github.com/kolascoco/whales2human/blob/79c77db88d6862eed8e99014cb8f9627c69eeba9/experiments/change-order-plan.md) · [T02](../current/shared-rhythm.md) · [Inside the opening](../failed/inside-opening.md)

**On 11 shared dates, agreement minus earlier agreement was −0.6 percentage points toward role 1 and +1.8 toward role 2.** In 84 exchanges the previous opening was still incomplete or ended at the other onset.

## Separate the two directions

Compare the sign of A’s last completed opening change with the sign of B’s new change. Subtract agreement with B’s preceding change. Each change compares consecutive openings of the same local role. Use both role directions on the same dates. Zero steps would be excluded. None occurred among the 413 exchanges.

The raw count was 230/413 agreements versus 216/413 earlier. The date-mean advantage was 10.50 points versus 3.39 pooled. Its range was −40 to +100 points. On 24 April 2014 the single example agreed only with the new change. It had no reverse direction that day. Dropping 2 March 2015, the busiest date with 176 exchanges, gives 11.10 points overall.

On 11 dates with both directions, agreement toward role 1 was 54.94% versus 55.51% for the earlier change. Toward role 2 it was 53.66% versus 51.88%. Removing the busiest date leaves −0.88 and +1.44 points respectively. In the table, net counts subtract earlier agreements from current ones within each direction. Unlike [the error forecast](https://github.com/DenisSergeevitch/whales2human/pull/1215), this comparison ignores the size of a step.

In the original split, 210 alternating starts gave +5.02 points and 203 overlapping starts gave −1.10. Previous means earlier by onset. In 84 cases the previous B interval ended at or after A started. Neither a clean pre-cue comparison nor the identity of a leader follows from this ordering.

## Which recordings count

The initial 1,430 focal candidates lost 183 rows to timing, identity or overlap checks and 70 more to six recording exclusions for rounded click collisions. The remaining 1,177 calls form 159 uninterrupted streams across 12 dates. Reconstruct click times on the 100 ns storage grid, then round to milliseconds. This precision does not bound acoustic uncertainty. Resolve abbreviated recording keys with S01, then check onset, count and intervals. The [T-686 tables](../../experiments/galapagos-ocean/extensions/DOMINICA.md) link 1,134 calls and flag 73 possible dual credits. These are local annotations. The analysis cannot independently locate callers, separate echoes or bound arrival times at another whale.

For the two-role comparison use S01 seconds and the stricter credit flags. Among 3,088 role 1 or 2 starts, exclude 1,159 short histories, 768 with the wrong order, 462 incomplete or tied arrivals, 14 delays over ten seconds and 272 failed continuity or quality checks. Do not bridge third roles or ambiguous marks. Require consecutive accepted focal records. The latest A starts after the previous B starts and finishes strictly before B on this recorder. Earlier A and B histories are complete when scoring B. Shared bouts, unobserved activity, prior motion and propagation remain unresolved. Abstain on all identified-recipient claims.

The [plan](../../experiments/change-order-plan.md) lists the recording dates. Group all tags on the same date. Earlier studies, including [#1161](https://github.com/DenisSergeevitch/whales2human/pull/1161), used related material. No unused dates remain in this comparison. Windows and wearers can recur. Date ranges and omission of the largest date describe sensitivity of the stored scores. They give no confidence interval for independent encounters.

## Reproduce the comparison

From the repository root, use Python 3.11 or later. The first command checks the [date table](../../experiments/change-order.csv) with the standard library. The second independently reconstructs the main result from the pinned files outside the clone using [the same script](../../experiments/change-order.py). Replace the two input paths. The source replay was tested with Python 3.13.11 and the standard library.

```sh
python3 -I experiments/change-order.py
python3 -I experiments/change-order.py /data/Results.xlsx /data/sperm-whale-dialogues.csv
```

Expect `original   n=413   dates=12   equal-date=0.105043   pooled=0.033898`. The reported metric is agreement minus earlier agreement as a fraction of exchanges. The external replay checks input digests, event counts and each date against the table. It uses the committed T-686 derivatives. It does not reconstruct sensor traces or rerun every original diagnostic.

[Diamant, Gruber, Gero and Beguš, 2026](../../SOURCES.md#s82r-recording-identifiers) supplied S82R allcodas timing and focal labels. [Sharma et al., 2024](../../SOURCES.md#s01-dominica-dialogues) supplied S01 dialogue times, local roles and linkage, with fieldwork and original annotation by Gero and the Dominica Sperm Whale Project. Project CETI hosts the pinned releases. Use original links only. No separate S82R data license was found. The S01 deposit has CC BY 4.0 terms. See [T-686](../../experiments/galapagos-ocean/extensions/SOURCES.md#dominica) for the derived overlap flags.

## Decision

Direction unresolved. Compare both directions after verified arrivals on new tag pairs with pre-cue observations.

Codex prepared the analysis and wrote a separate source replay. A separate agent checked the original timing and coverage audit. This publication replay checked the date results against the archived analysis. All outcomes were known before publication. There was one primary question, H1. The other five were exploratory follow-ups in the same family.

Related analyses on overlapping material · [H1](https://github.com/DenisSergeevitch/whales2human/pull/1211) · [H2](https://github.com/DenisSergeevitch/whales2human/pull/1212) · [H3](https://github.com/DenisSergeevitch/whales2human/pull/1213) · [H4](https://github.com/DenisSergeevitch/whales2human/pull/1215) · [H6](https://github.com/DenisSergeevitch/whales2human/pull/1217)
