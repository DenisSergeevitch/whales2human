# T-2934 · Hawaiian pulse spacing when coda rhythm favors the rival

Pulse spacing selected the near-delay reference in **23 of 30** comparisons where the far reference had the closer coda pattern. Recency selected the near reference in **16 of 30**. Only one of these comparisons came from outside 19 July. The planned field coverage requirement was unmet.

[T-2934](https://github.com/DenisSergeevitch/whales2human/pull/2934) matched two completed references by age, one from each of two delay bands relative to a query. Its 100 µs criterion was met by 50 near references and one far reference. This comparison keeps those exact triples and asks whether pulse spacing retrieves the near reference when the click count and ordered, duration-normalized timing give a different answer. The pattern distance compares click count first and the shape of the cumulative timing curve second. [T-2908](https://github.com/DenisSergeevitch/whales2human/pull/2908) compared tempo, level and spectrum on references screened for a minimum pulse separation.

## Where the two measures disagree

| Cases | Queries | Reference pairs | Field encounters | Pulse | Pattern | Recency |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All matched | 72 | 41 | 3 | 58 | 42 | 38 |
| Pattern chooses far | 30 | 23 | 2 | 23 | 0 | 16 |
| Pattern chooses far, first query per pair in this subset | 23 | 23 | 2 | 18 | 0 | 12 |
| Pattern chooses far, no loose or turning row | 14 | 13 | 1 | 11 | 0 | 6 |
| Pattern chooses far, all three click counts equal | 3 | 2 | 1 | 2 | 0 | 1 |
| Same count, first query per pair in this subset | 2 | 2 | 1 | 1 | 0 | 1 |

Counts give correct choices of the near-delay reference. There were no ties. Of 944 measured runs, 439 were below the likely threshold, one failed the flags and 133 failed the pulse screen. Of the 371 retained runs, 299 had no matched pair. All 72 matched triples had usable timing vectors. The four July 22 queries never favored the far reference by pattern. September 18 supplied two queries and only one in the primary subset, where spacing won and recency lost. On July 19 the scores were 22 and 16 of 29. Giving both fields equal weight yields 87.9% for pulse and 27.6% for recency, with the one September case contributing half the weight. The single-field omission gains are +20.7 and +100 percentage points. The plan required two contributing fields outside July 19.

Pulse missed primary query rows **366, 428, 458, 462, 488, 615 and 804** (zero-based data indices). In the equal-count subset, rows 482 and 483 both chose the near reference using the same pair, and row 615 chose the far reference (pulse errors 2,742 and 490 µs). Keeping the earliest query per pair leaves pulse and recency tied in this subset. The previously examined overlap also gives opposing decisions. For row 803 pulse chose near, with 6 versus 157 µs error. For row 804 it chose far, with 341 versus 190 µs. [Overlap analysis](https://github.com/DenisSergeevitch/whales2human/pull/2924) · [Receiver check](https://github.com/DenisSergeevitch/whales2human/pull/2940).

## What remains open

This support comes from a selected sample of detected runs on eight previously used fields. The catalogue's projected delay is a local path proxy. Turning, reflections, poor click recovery and differently identified callers with similar pulse spacing remain possible. The result leaves open whether pulse spacing outperforms recency when tracked emitters produce rhythmically similar codas. A new test needs synchronized observations of both emitters, comparable reference ages and enough equal-count pattern disagreements across multiple fields.

[S08](../../SOURCES.md#s08-hawaiian-array) · @SeiOkami with OpenAI Codex · 25 December 2026 · [#3126](https://github.com/DenisSergeevitch/whales2human/pull/3126). [Frozen plan](../../experiments/recheck-hawaii-age-matched-pattern/plan.md) · [Replay and verification](../../experiments/recheck-hawaii-age-matched-pattern/README.md).
