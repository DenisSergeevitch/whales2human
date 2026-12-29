# Reproduce T-3651 · Can call order prevent substitute links?

[Finding](../../theories/current/coda-sequence-links.md) · [Main plan](plan.md) ·
[Loss plan](loss-plan.md) · [Pull request](https://github.com/DenisSergeevitch/whales2human/pull/3651)

Use Python 3.11 or later, standard library only. From the repository root
put the original [Project CETI dialogue CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
outside the checkout. Do not convert its line endings. Set `S` to its path.

```sh
S=../sperm-whale-dialogues.csv
python3 -I experiments/coda-sequence-links/test_matching.py
python3 -I experiments/coda-sequence-links/run.py "$S"
python3 -I experiments/coda-sequence-links/check.py "$S"
python3 -I experiments/coda-sequence-links/loss.py "$S"
```

Expect all 512 three-by-three graphs to pass and the last three outputs
to match [result.txt](result.txt), [recount.txt](recount.txt) and
[loss.txt](loss.txt). The main analysis imports the existing [T-3207
reader and matcher](../recheck-interior-gap-covariance/score.py) only
after verifying the LF-normalized SHA-256. The ledger is the checked-in
[tools/coda-pairs.csv](../../tools/coda-pairs.csv). Input checksums and
all selections are in [the plan](plan.md). No other checkout or pending
PR is needed. No manual decisions.

## Which numbers were already known?

The broad nearest-gap comparisons on the same dates were known when
[the main plan was recorded](https://github.com/Serouce/whales2human/commit/c0ec53c8a9411033b2f2c639c0fcf4fb72eba92c).
The [assignment results](https://github.com/Serouce/whales2human/commit/32d486a6a7255a9b9d21656be01e8a5117cf837a)
precede the [additional loss plan](https://github.com/Serouce/whales2human/commit/366515218b14b11978c46eb8da1f4cfcc5f8f9bc).
The parent comparison was adapted from [T-3447](https://github.com/DenisSergeevitch/whales2human/pull/3447).
The four-gap suggestion by @sergey-nechaev is a [comment](https://github.com/DenisSergeevitch/whales2human/pull/3464#issuecomment-8098924384)
on @alitsvin's [T-3464](https://github.com/DenisSergeevitch/whales2human/pull/3464).
It differs from that study's test of the middle click alone.
[T-3187](../../theories/current/id-coincide.md) separates repeated
views from different performances.

## Reading the output

After the date and rule, `n` counts reference queries and `pass` their
in-gate pairs. With everything present, `same other skip` partition
the queries. `may` counts reference edges in at least one optimum.
After removing the assigned partner, `sub skip1` partition the same
queries and `maybe` includes optional substitutions. For the second
deletion `twice` counts eligible query–rival combinations and
`forced2 possible2` count that specific alternative across all and
any best assignments. The second loss is only tested when the rival
has a reference partner to delete.

For the full candidate graph, `size unique possible` count the maximum
size, mandatory edges and edges in at least one optimum. For local
rules these all count issued choices. `extra` counts all issued edges
outside the reference, including `neither` with no roster endpoint.
That larger denominator matters for B queries at 2 ms. Each alternative
line reports the two maximum gap errors, start separation on the
candidate device and a flag per rule with both rows present, then
after one loss and, where defined, two. `Y` is mandatory, `?` optional,
`-` absent. No alternative line means no other in-gate candidate.

## Cross-checks

[matching.py](matching.py) builds longest chains of edges ordered by
both starts. An edge belongs to a best chain if its longest prefix
and suffix, counting it once, reach the overall maximum. All longest
chains containing that edge put it at the same rank. A unique eligible
edge at that rank is mandatory. For unconstrained one-to-one matching
the program instead tests removing each edge or requiring it.

[check.py](check.py) reads both inputs afresh as fractions and calculates
the answer on a two-dimensional grid of start times. It intersects
and unites sets across tied optima. Its final assertions compare
newly computed counts to saved totals. [test_matching.py](test_matching.py)
exhausts small graphs, including tied start times. [loss.py](loss.py)
checks the lower bounds and deletions with both ordered algorithms.

## 27 December follow-up on one displaced mark

The [review on behalf of @crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3651#pullrequestreview-6518885666)
supplied the four-of-five rule and the expected 331 passes, 330 required
links, 27 nearest A→B substitutes and zero forced after one loss. The
[plan](four-marks-plan.md) at [adab98f57](https://github.com/Serouce/whales2human/blob/adab98f574d4c78bc577107fa28c5d8ef363cfd3/experiments/coda-sequence-links/four-marks-plan.md)
preceded our replay of that rule and the new tests of possible
substitutions and second losses. Use the same S01 file from the root.

```sh
python3 -I experiments/coda-sequence-links/test_four_marks.py
python3 -I experiments/coda-sequence-links/four_marks.py "$S"
python3 -I experiments/coda-sequence-links/mark_check.py "$S"
```

Expect 625 shift profiles and 1,024 small graph and order cases, then
[four_marks.txt](four_marks.txt) and [mark_check.txt](mark_check.txt).
In the first output `refF` and `refP` count mandatory and possible
reference links. `other` counts unlisted links. After hiding a partner,
`may must` count queries with a possible and a compulsory substitute.
`pairP pairF` count alternatives after removing their own partner too.
Only the four-mark rule has `anyP anyF`, counting queries for which
some second deletion works. Each direction has 366 queries. A possible
link need not be issued.

After seeing those results we recorded a [second plan](mark-check-plan.md)
at [c2ef5b8ee](https://github.com/Serouce/whales2human/blob/c2ef5b8ee55f13a3e035d030241d948b9a84b602/experiments/coda-sequence-links/mark-check-plan.md). Its [recount](mark_check.py)
uses the fraction reader from check.py, integer times, sorted shifts
and a second way to test deletions. Compare the longest chains
containing and avoiding each alternative. Removing one row shortens
a constrained maximum by one exactly when every maximizing chain uses
that row. The program tests this on 18,432 small graph cases with one
edge and one lost row specified. In the real data `lostRows` counts
distinct deleted rows affecting any unlisted link, `edges` counts
distinct such links and `query` counts the original partner tests.
P includes F throughout. The last four columns for clock 1 match
the two directions of `anyP anyF`.

After seeing 326 required links on clock 4 we added the explanation
at [c22b42202](https://github.com/Serouce/whales2human/blob/c22b42202bb791d83183e5cf99345a57cd53ee99/experiments/coda-sequence-links/mark-check-plan.md), then the rounding example
at [63085b1dc](https://github.com/Serouce/whales2human/blob/63085b1dc844d5fe66913e82e53f9b198cb78d08/experiments/coda-sequence-links/mark-check-plan.md). Both are post hoc. A separate
Terra calculation also checked the new 330 and the four possible,
zero compulsory substitutions per direction after one loss.

## Credit and limits

@Serouce is the accountable owner. Codex drafted the design and analyses.
A separate Terra analyst reconstructed the order result and deletion
bounds from the plans before reading the implementation. The earlier
nearest-gap baseline was known. These checks reuse the same records.

Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus,
Antonio Torralba and Jacob Andreas, Project CETI and the Dominica Sperm
Whale Project, [2024 paper](https://doi.org/10.1038/s41467-024-47221-8).
Use [S01](../../SOURCES.md#s01-dominica-dialogues) revision
`7228c8eed2cc27ddd23b74c51aeccec9d762389e`. The [Zenodo record](https://doi.org/10.5281/zenodo.10817697)
lists CC BY 4.0. Separate terms for the GitHub file are unclear.
Credit to @SeiOkami for [T-3207](../../theories/current/interior-gap-covariance.md)
and @lemonleks for [T-3074](../../tools/coda-pairs.md).
Only original analysis and derived summaries here. No recordings,
labels of individual whales or copied source rows.
