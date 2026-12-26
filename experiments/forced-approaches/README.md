# T-3152 · Could a different preceding call undo the apparent approach?

[@ivan-magda with OpenAI Codex · #3152](https://github.com/DenisSergeevitch/whales2human/pull/3152)
· [Frozen plan](plan.md) at [c3d2eb84](https://github.com/ivan-magda/whales2human/commit/c3d2eb84c5c0de1cda614769c8d3584c61bff63f)
· [Parent](../count-convergence-results.md) · [Coda choice guide](../../theories/current/coda-choice-summary.md)

**Only 7 of 496 returns could change from an approach to a miss or
vice versa.** The other call's particular count was almost never
testable in this comparison. Even before imposing conversation and
timing constraints, only 13 scores could change. This limits what
we can learn from the near tie with shuffled counts.

Take a returning role B that last gave eight clicks. A different role
A gives nine and B returns with nine. B has come closer. Substitute a
five-click A and B has moved away. Both readings are possible in the
10 April 2015 recording. Exchanging the two intervening calls there
changes two approaches into two misses. In contrast, a return from
four to five would count as closer whether A gave six or nine.
Even two choices can give no information about the pairing.

## What we could change

Rebuild @embriodead's [T-1242](../../theories/failed/count-convergence.md)
single returns on 14 already examined Dominica tag dates. Keep the
recording, two role numbers, B's previous count, B's return and all
onsets fixed. At B's onset take the last eligible A to finish at least
250 ms earlier. Measure whether B's complete count is strictly closer
to A's than B's preceding count was. Keep only unequal starting counts.
The parent recorded 97 + 19 + 9 approaches in the tag panels. We recover
all three totals. The 33 May approaches in separate S04 sheets are
outside this audit, as are the parent's three-return paths.

Give each A token to exactly one slot in its group. A token can stay
put. In the local comparison stay within one annotated conversation
(Bout), freezing triples crossing a boundary. In the timing comparison
the donor at A's original start must still be the unique last eligible
finisher. See the [rules](plan.md) and the [reason for the conversation
check](../../theories/current/one-name.md). The two restrictions together
were primary.

| Allowed replacements | Observed approaches | Forced approaches | Returns that could change | Minimum to maximum approaches |
| --- | ---: | ---: | ---: | ---: |
| Counts only, as in the parent | 125 | 120 | 13 | 121 to 133 |
| Same conversation | 125 | 122 | 7 | 122 to 129 |
| Finish in time | 125 | 120 | 13 | 121 to 133 |
| Both | 125 | 122 | 7 | 122 to 129 |

The parent's unrestricted mean on this subset is **126.368**. Under
both restrictions, 122 hits and 367 misses are invariant. Three hits
can become misses and four misses can become hits. The fraction of
forced hits is 97.6%, ranging from 96.6% to 99.2% on dropping each
date. The planned majority prediction holds. These are finite assignment
bounds and deletion checks. They give no population interval.

A replacement can appear in a permutation exactly when it belongs to
a cycle of allowed replacements. Finish the cycle and leave every
other slot fixed. [The scorer](run.py) finds these cycles by mutual
reachability, then optimizes total hits separately. Individually possible
changes need not be possible together. For example, count alone allows
five hits to be undone individually but at most four together.

| View on [date in plan](plan.md) | Unequal | Approaches | Forced | Could change |
| --- | ---: | ---: | ---: | ---: |
| 106a | 26 | 5 | 5 | 0 |
| 114b | 1 | 1 | 1 | 0 |
| 119a | 3 | 1 | 1 | 0 |
| 061b | 295 | 67 | 66 | 5 |
| 078a | 32 | 11 | 11 | 0 |
| 085a | 29 | 9 | 9 | 0 |
| 090a | 11 | 3 | 3 | 0 |
| 091b | 6 | 2 | 2 | 0 |
| 097a | 2 | 2 | 2 | 0 |
| 100b | 28 | 7 | 5 | 2 |
| 103a | 29 | 9 | 9 | 0 |
| 115b | 11 | 2 | 2 | 0 |
| 133b | 15 | 3 | 3 | 0 |
| 134a | 8 | 3 | 3 | 0 |

Dropping 31 March and 1 April together leaves 117/120 forced hits
on 479 returns. Dropping the suspect recording sw061b00 alone leaves
83/86 on 337. Requiring A to start after or at the preceding B's end
leaves 82/84 on 276. These checks rebuild the comparison groups.

## What explains the narrow range?

[Added after scoring](diagnostics.md). For 110 of the 125 approaches
there was no feasible different count. For 12 more, another count was
available but the return still came closer. All seven changeable scores
had Focal=0 for the return. None of 181 Focal=1 returns (44 approaches)
or 15 with missing flags could switch. This conditions on annotations.

Including the 747 equal starts as both slots and donors gives more
freedom. With both restrictions 33/1,243 scores could change and
115/125 approaches remained forced (total range 117 to 145).
With neither, 60 could change and 106 remained forced (112 to 157).
This changes the question. An initially equal pair cannot get closer,
and the parent's signed score also distinguished widening from a tie.

During that extension an early version let ten tied histories through
and read the focal field as integer text. The independent comparison
failed and a field tally exposed the flag format. After excluding ties
again and preserving decimal flags and blanks, the primary output
matches the original run at 63faeda2. [The second program](check.py)
reconstructs all 496 triples independently, tests the midpoint between
B's counts and tries explicit one-to-one matches for opposite scores.
It also verifies that 122 and 129 are attained. Codex wrote both.

## Limits and next observation

The records are 3,185 annotated calls with 17,973 listed clicks in
157 recording keys. Exclusions in order were 344 without recent history,
10 unusable priors, 13 unknown intervening endings, 1,565 without an
eligible A and 10 ties, then 747 equal starts. All remaining returns
have counts. Conditioning on a marked return says nothing about the
chance of returning or silence. No training or new encounters.

These are alternative assignments at fixed decisions. A call reused
as history stays fixed there. Donor durations need only satisfy the
selection rule. The assignments need not form a realizable recording.
The same clock orders annotations, with no independent direct arrivals,
sample or drift bounds, masking check or movement history. Roles may
pool callers, clicks or echoes may be shared, and Focal cannot establish
attachment. We cannot tell who heard whom or exclude copying.

Before another test, check for repeated prior counts with incoming
counts on different sides of plausible returns. Seek independently
localized calls with movement and uninterrupted coverage on unused
dates. Compare a forecast from B's own counts and prior activity with
one adding A. A null comparison that rarely changes the score cannot
resolve this question.

## Replay

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) from Maor Assayag,
Shane Gero, Orr Paradise and Roee Diamant (2026), fieldwork by the
Dominica Sperm Whale Project. The separate dataset licence is unclear.
Keep the verified CSV and detailed output outside the repository.
Use Python 3.12 and SciPy 1.17.0 from the repository root. No manual
event selection. Set D to an external directory.

```sh
mkdir -p "$D"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/codas.csv"
python3 -I experiments/forced-approaches/run.py "$D/codas.csv" --rows > "$D/results"
grep -Ev '^(view|case|diagnostic) ' "$D/results"
awk '/^diagnostic /{print $3,$4,$5,$6}' "$D/results" | sort | uniq -c
python3 -I experiments/forced-approaches/check.py "$D/codas.csv" "$D/results"
python3 -I experiments/forced-approaches/run.py "$D/codas.csv" --all
```

Expect `verified rows, hits, forced, flippable: 496 125 122 7`.
Local view lines give mark counts and first and last onsets, not
coverage. Case lines give the P, A and B CSV rows (header is 1), hit,
possible change and one alternative A row or a dash. Diagnostic lines
give B row, hit, possible change, availability of another count and
Focal. Both programs check the pinned SHA-256 before analyzing marks.
