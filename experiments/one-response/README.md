# T-3779 · One reply, two questions

Performed by: @weals-theater (with OpenAI Codex) · 27 December 2026 · [Plan before scoring](https://github.com/weals-theater/whales2human/blob/28fbe691591e5dc29ecbfcf01fe433992d860db5/experiments/one-response/plan.md) · Exploratory methods check on reused dates

**If three loose matches are validated, either comparison can point either way. Four of the nine combinations are impossible.** With all strict matches held positive, reversing both signs at once takes at least five such validations. The same assignments must explain both answers.

## The comparison

In [#3272](../../theories/failed/listener-tag-gap.md), @aklto kept 160 codas credited to a tag wearer A. All 160 had a nearby mark on B’s tag. On 118 the number of clicks agreed and every gap matched within 2 ms (strict). The other 42 had a looser match. The strict split failed a depth balance check. Neither class tells us what B heard.

Did B start in the ten seconds after A finished? Or did B start in that time **before A started again**? The [review by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/3272#issuecomment-8088562692) already found 28/118 versus 17/42 for any B and 22/118 versus 8/42 for B first, and studied [credit assignment and clock changes](https://github.com/abarsegov/whales2human/blob/afe7f7159ed42d839d5f6abfc1639e3a490e9bc1/experiments/listener-credits.md). The 45 windows use just 38 distinct first B starts.

We ask what holds **jointly** when those starts can each be credited once, and the classification of the copies may also change. [T-2720](../../theories/current/reply-witness.md) checked whether simulated replies can share a timeline, as the [guide to chance comparisons](../../theories/current/chance-summary.md) explains. Here the starts are recorded. The uncertainty concerns which window gets credit and which marks a hypothetical blind check would validate as copies.

* Assign each first B row to one of the windows naming it first. Uncredited windows stay in the sample and score zero twice. Five rows have two choices and one has three, giving 96 assignments.
* Compare opposite labels within a date, direction and exchange (split eligible A starts at gaps over 60 s). Require equal prior B activity, any credited B start in the 10 s **before** A started, yes or no. Require a comparable pair on each contributing date. This crude control leaves much of [B’s own cycle](../../theories/current/pause-summary.md) unmatched.
* Give each comparable pair equal weight. Subtract the negative-label window’s score from the positive-label window’s, once for any B and once for B first. Sum each difference. Larger exchanges can contribute more pairs. Count signs including ties. No independent-pair inference.
* First call only strict copies positive. Allow exactly k of the 42 loose-only copies to become positive, with **arbitrary** dependence on B’s activity and the outcomes. Use the **same** labels and credits twice. Also test one strict failure. The data do not estimate those error rates.

## What can change together?

The signs below are in order **any B, B first**. For example, `−+` means a lower any-B score and a higher B-first score among positive labels. All strict marks are positive here.

| k | Comparable pairs | Possible signs together | Allowed separately but impossible together |
|---:|---:|---|---|
| 0 | 190–243 | −+ | none |
| 1 | 178–246 | −+, 0+, ++ | none |
| 2 | 168–247 | −+, −0, 0+, ++ | +0, 00 |
| 3 | 153–248 | −+, −0, −−, 0+, ++ | +−, +0, 0−, 00 |
| 4 | 141–248 | all except the two at right | +−, 0− |
| 5 | 133–248 | all nine | none |

At k = 3 the two sums can be (2, 3) or (−8, −1), but taking the first coordinate from the first case and the second from the other is impossible. At k = 5 even (1, −1) works. This meets the [planned test](plan.md#decision-and-checks). **One** validation can already reverse any B. Two can tie B first, three reverse it. Allowing one strict failure instead makes any B reversible even at k = 0, and all nine combinations possible at k = 4.

Starting at six loose validations some configurations lose support on a date. With no strict failure and k ≥ 40, fewer than three negatives remain and no configuration supports every day. Never call lack of support a tie.

### The three dates do not agree

At k = 0 with no strict failure the pooled sums always have opposite signs. The two signs are much less secure on individual dates.

| Dates retained | Any B sum | B-first sum |
|---|---:|---:|
| 29 April 2014 | −5 | 1 to 2 |
| 31 March 2015 | −10 to −3 | −2 to 1 |
| 1 April 2015 | −7 to 3 | 12 to 22 |
| Without 1 April | −15 to −8 | −1 to 3 |
| Without 31 March | −12 to −2 | 13 to 24 |
| Without 29 April | −17 to 0 | 10 to 23 |
| All three | −22 to −5 | 11 to 25 |
| All, allow reuse | −21 | 18 |
| All, ignore prior B status | −45 to −21 | −1 to 24 |

These are exact assignment ranges under the stated rules. They give no sampling confidence interval. They leave the original ten-second contrast and its failed balance check intact.

## How to check another study

Use one graph of first starts, one definition of the comparison cells, and one classification per cue. If a cell has N cues, P positive labels, Y successes and T successes among positives, its numerator is **NT − PY** and it supplies **P(N−P)** pairs. Enumerate the shared credits first, then the number of validations in each of three categories (no credit, B after A again, B first) within each cell and strict status. [score.py](score.py) adds these counts across disjoint exchanges, carrying both sums and the dates with support. It retains the smallest and largest pair count at each state. A repeated B must never be resolved independently in different cells.

**Post hoc proof of the five-change threshold.** Let U and V be the two sums. For a fixed credit assignment a validation adds Ny − Y to a sum, where y is that cue’s score and Y is its cell’s total. This also works for any linear combination. Take the k largest changes, then maximize across all 96 assignments. Maximum U − V at k = 0 through 3 is −22, −14, −6 and 0. At k = 4, searching weights 1 through 10 gave **U − 2V ≤ 2**. Positive U and negative V would require at least 3. This short check uses the same reconstructed cases.

## Which cases can we recover?

[roster.py](roster.py) uses the [pinned #3272 summaries and S19A](plan.md#roster-before-scoring). **We did not replay S06 pressure.** Of 240 candidates inside both spans, the published 5 m rule removes all 60 without any loose copy and 20 with one. On 19 March 2015 none qualifies. The remaining direction counts, prior differences and rounded means force four more omissions on 29 April. Ten must be removed among 54 strict calls on 31 March, with a total of 94 recent nonwearer marks counted across their prior windows.

There are **448,833,566** subsets satisfying the selected summaries. Further published response and overlap checks remove none. The [listed constraints](plan.md) allow more possibilities than a pressure replay might. No claim that each could arise physically. Every uncertain row lies in one of seven exchanges with **no** first B start anywhere in their windows. Removing rows may split these exchanges. It cannot change which rows get credit or contribute a nonzero numerator. The number of loose labels there stays fixed. The code handles every such split in counting support. Through k = 5 all rosters support all three dates and give the same attainable signs.

**Post hoc clock check.** [stress.py](stress.py) moves each pair’s offset independently by up to 20, 50 or 100 ms with opposite shifts in the two directions. Test all changes in order and the ties, keeping the original cohort, double-credit decisions and strict labels. No first B row changes. Holding prior activity fixed still gives `−+` at k = 0 with no strict failures. Two prior flags can change. Moving them too gives sums −22 to −4 and 5 to 31 at 100 ms. These are chosen stresses. They cannot verify emission order.

## Replay and limits

Use Python 3.10 or later, standard library only. Set D to the parent of the S19A directory.

```sh
python3 -I experiments/one-response/test.py
F="$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/one-response/score.py "$F"
python3 -I experiments/one-response/stress.py "$F"
python3 -I experiments/one-response/certificate.py "$F"
```

A second implementation [certificate.py](certificate.py) uses the same reconstructed candidates but groups deletion counts by frequency, then enumerates the 96 full allocations and adds one change at a time. It confirms 448,833,566 masks, 32 numerator pairs before any changes and **1, 3, 4, 5, 7, 9** sign pairs at k = 0 through 5. Even ignoring all exchanges with uncertain membership, losing a date needs at least six validations. This checks the arithmetic, conditional on the shared reconstruction.

The tests compare 512 tiny graphs and label settings against direct pair enumeration and check 78 two-date states, including a deletion that splits an exchange. The main output reports all k, strict failures, pair extremes including unsupported cases, joint signs among supported cases only, then signs excluded from the marginal product. A dot means the empty set.

[S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project recordings. [S06 v2](../../SOURCES.md#s06-depth-and-posture), Jacobs et al., via #3272 counts. No source rows included. [Known faults](../../tools/known-faults.md) include shared clicks, surface gaps, loudness-dependent roles and double credits. Matching and exclusions use later annotations. No prospective forecast, new encounter, verified listener, or evidence of hearing. A decisive check needs synchronized recordings with blind copy validation and independent caller labels, then the same two endpoints on fresh dates. Stage 5 stays unchanged.
