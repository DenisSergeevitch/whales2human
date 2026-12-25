# Smoothing erased too many marks from unaltered sixes

T03 · [#1308](https://github.com/DenisSergeevitch/whales2human/pull/1308) · @apodgaiko with OpenAI Codex · 2026-12-22 · exploratory
· [Plan 502c8afed](https://github.com/apodgaiko/whales2human/blob/502c8afed73e4081c560838f74e414d9762213dc/experiments/extra-mark-plan.md)
· [Replay](../../experiments/README.md#extra-mark)
· [Boundary question](../current/endings.md)

**Retire automatic erasure under the 1% insertion scenario.** Smoothing
restored the exact five in 52.84% of insertion trials by date, but
altered 7.73% of unmodified sixes. At that hit rate it would need
to alter fewer than 0.534% to beat leaving every row alone.
The 1% is hypothetical. We do not know how often extra marks occur.

## Test

Use [Hersh et al. and Pacific teams, S02 v2](../../SOURCES.md#s02-pacific-codas).
Of 24,237 rows, omit 14,075 other lengths, 214 unnamed clans, four
partial dates, 145 with gaps below 30 ms, 22 repeated vectors within
clan and date and 104 without both lengths on the same clan-date.
On each of 6,688 fives insert one mark at a third, half or two thirds
of each gap separately. Leave 2,985 sixes unchanged as controls.
These are labelled rows on 177 dates, with no individual assignment
or separate audio check. No fitting, no cross-date borrowing, no
claim of independent biological replication. Earlier Pacific analyses
used this catalogue. No other recording view is added.

At mark six erase a unique interior mark only if doing so at least
halves the sum of absolute changes between consecutive gaps and
minimizes that sum strictly below the original. Compare merging
the shortest unique adjacent pair if it spans at most a quarter
of the call. Also move every smoothing edit by one, two or three
slots cyclically, preserving abstentions. Score exact restoration,
including leaving controls intact. Give each source row equal weight
within its class and date, then average dates equally. The 12 edits
to a five are variants of one case.

| Rule | Exact at 1% | Smoothing minus rule, percentage points (95% interval) |
| --- | ---: | ---: |
| Keep | 99.0000% | −7.1219 (−9.6970 to −4.5469) |
| Smooth | 91.8781% | — |
| Short pair | 71.8140% | +20.0640 (+15.1768 to +24.9513) |
| Rotate +1 | 91.3529% | +0.5252 (+0.4713 to +0.5791) |
| Rotate +2 | 91.3517% | +0.5264 (+0.4725 to +0.5802) |
| Rotate +3 | 91.3598% | +0.5183 (+0.4633 to +0.5732) |

Intervals use paired date differences and 1.96 standard errors.
Dates may share animals and conventions. On 112 dates smoothing beat
keeping, on 51 it lost and on 14 it tied. Gains cannot exceed one
point, while a false edit can cost much more on a date with few sixes.
Omit one date at a time and the mean deficit ranges from 6.5999
points (2014-03-29 omitted) to 7.1681 (1985-03-08 omitted).
Omit one clan and it ranges from 5.2242 (SI) to 9.6687 (REG).

| Clan | Dates | Fives | Sixes | False edits on sixes | Smooth at 1% | Short pair at 1% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FP | 23 | 497 | 783 | 22 | 93.2969% | 27.2351% |
| PALI | 12 | 284 | 123 | 40 | 67.3958% | 60.5428% |
| PO | 15 | 605 | 470 | 1 | 99.4637% | 96.9651% |
| REG | 50 | 4383 | 871 | 15 | 98.3469% | 96.6904% |
| RI | 16 | 220 | 204 | 3 | 97.4276% | 48.6119% |
| SH | 46 | 563 | 344 | 19 | 92.8033% | 72.3485% |
| SI | 15 | 136 | 190 | 78 | 71.3830% | 64.2232% |

**PO is a counterexample to a uniform loss.** Across all clans pooled
by row, smoothing made 60,660 edits on 80,256 insertions. It restored
60,174 exactly, chose 486 wrong slots and abstained on 19,596.
It touched 178 of 2,985 controls. The short-pair rule made 45,636
edits, 43,057 correct, and touched 968 controls. REG contributes
50,130 of the smoothing hits. At equal class weights, still averaging
dates, smoothing scores 72.5561% against 62.8788% for short pairs
and 50% for keeping. This difference explains why a balanced test
would recommend the wrong action in the rare-error scenario.

On CSV line 4089 (1985-03-11), both rules remove mark two from an
unchanged six. On line 16758 (2000-10-03), split gap one at one
third. Smoothing removes mark four and leaves the insertion in place.
An independent implementation using absolute mark times and exact
fractions reproduced all actions, exclusions, scores and omissions.

Unlike [T-780](splice-slot.md), this test adds a mark instead of
removing one. The fixed fractions do not simulate an actual detector.
New subintervals can be shorter than the 30 ms source filter.
Unchanged rows may themselves contain annotation errors. Clan labels
describe catalogue strata, not independent assignments of callers.
No claim about hearing or communication follows. Next compare blinded
human adjudication of genuine extra detections with intact controls on
new audio, measuring the error rate before choosing an edit policy.
