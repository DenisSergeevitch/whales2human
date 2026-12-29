# Can a noisy sequential audit certify excess switching?

T-4420 · 28 December 2026 · [#4420](https://github.com/DenisSergeevitch/whales2human/pull/4420) · Performed by: @weals-theater with OpenAI Codex

**Updated recording cutoff.** After removing both roles from 30,625 s
on the affected tag, the main design has 2,829 packets. It would take
146 clean checks or 290 with one flag. [The updated calculation](#ending-the-whole-affected-recording)
leaves the original verdict unchanged. [Reviewer dependence](calibration.md)
shows when a different stopping rule can work with weaker calibration.

**A clean run of 148 reviews would suffice on 2,863 starts under the
planned conditions.** One flag allows another chance at 294 reviews.
Reusing an ordinary 5% test at every look risks a false certificate
30.81% of the time in the worst case. The sequential rule brings this
down to 4.94%. That guarantee needs a sensitivity bound after any
review history. With only 80% sensitivity on average for each defective
packet, the sequential rule itself can reach 29.96% risk.

[Plan](plan.md) · [Packet proof](packets.md) · [Stopping proof](risk.md) ·
[Numbers](results.txt) · [All looks](schedule.txt) ·
[Open question](../../theories/current/audit-packets.md)

This is a design calculation. **No recordings were audited here.**
Both predictions held in their stated models. The models lack field
validation. A certificate would concern excess changes of *binary
role* on one fixed roster under specified recording limits. Neither
independent voices nor an effect of one caller on another follows.

## What costs a review?

Take the [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
role comparison on the 14 reused date groups with the late cut
in [#4398](https://github.com/DenisSergeevitch/whales2human/pull/4398).
Draw starts uniformly without replacement, concealing future draws.
For each start check one **packet**. It is bad if the row is spurious,
has the wrong binary role, overtakes any earlier surviving listed row,
or has a missed start after it and before its next surviving listed
neighbor in the corrected order. Even three such problems on the same
packet count once. Uncertainty, refusal or discrepancy gives one flag.
No retry. Overtaken rows incur no charge for that fact alone.

Checking a packet could require a synchronized reference over a long
stretch with several deleted or relocated rows. Reviewing the two
original adjacent entries alone can miss the relevant gap. This
changes the unit of review compared with
[#4036](https://github.com/DenisSergeevitch/whales2human/pull/4036),
[#4097](https://github.com/DenisSergeevitch/whales2human/pull/4097)
and [#4306](https://github.com/DenisSergeevitch/whales2human/pull/4306).
The question is whether correction of **any combination** of allowed
errors could remove the positive excess and how safely a review can
rule this out while continuing after a flag.

Fix blocks. Allow each surviving row to move earlier by at most
0.2 s, maintaining strictly increasing corrected times in the new
order. Permit at most one missed start between successive survivors,
none at the ends. For each block of corrected length n with b ones,
subtract 2b(n−b)/n from its number of switches and sum over blocks.
An empty block contributes zero. The [calculation](packets.md)
finds K, the minimum number of bad packets permitting nonpositive
total excess.

| Design chosen in advance | Starts | Listed switches | Listed excess | K | Minimum through K−1 | Minimum at K |
|---|---:|---:|---:|---:|---:|---:|
| All dates | 2,863 | 1,258 | +261.45 | 78 | +0.712 | −2.216 |
| Without largest date | 1,597 | 697 | +143.60 | 45 | +2.422 | −0.424 |

In both attaining completions each charged packet combines a role
correction with one missed start. Neither needs an overtake. Prohibiting
advances gives the same thresholds here, though a [short counterexample](packets.md)
shows this can fail elsewhere. At 0.2 s, prohibiting omissions gives
103 and 59. Allowing three missed starts per gap gives 48 and 28.
Those different thresholds would require recalibrating the review.

Date rank 4 supplies 1,266 starts and 44 of 78 charged packets in one
attaining completion. Omitting each date separately gives K from
45 to 79. [Date contributions](results.txt) use chronological ranks.
These reused groups offer no independent replication. The two rows
of the table are alternative rosters. Choose one before auditing.
A guarantee for either separately does not cover trying both and
reporting the favorable verdict.

## A schedule that can continue

Fix a completion. At each bad packet suppose the probability of a
flag is at least 80% given the packet **and the review so far**.
False positives are unrestricted. Compare an audit with K defects
to an equal mixture with zero and floor(K/4) defects. In these
reference experiments every defect independently flags with probability
80% and good packets never flag. Stop if the ordered history is at
least 20 times as likely under the mixture. The [proof](risk.md)
allows dependencies in the actual reviews. The reference risk is
the sharp worst case. No crossing means unresolved.

| Design | Repeated 5% tail | Sequential | Threshold 19 | First looks at 0, 1, 2 flags |
|---|---:|---:|---:|---|
| All dates | 30.815% | 4.943% | 5.177% | 148, 294, 374 |
| Without largest | 26.612% | 4.932% | 5.169% | 141, 276, 349 |

These are probabilities of **ever certifying falsely** under a
nonpositive completion. Threshold 20 is the first passing integer
in the planned search. The [schedule](schedule.txt) gives the later
looks. Compare cumulative flags at or below each listed limit and
stop at the first success. For example, two flags among 294 reviews
prevent certification there. If there are still two at 374 the
full-roster rule certifies. No resetting the count.

Recalculating for 50% conditional sensitivity requires 238 and 226
clean reviews. At 100% it takes 118 and 112. With 19 and 11 bad
packets respectively under the independent 80% reference, certification
by one third of the roster has probability 99.36% and 92.20%.
Adding independent 1% false positives on good packets drops this to
24.20% and 21.43%. Counted uncertainty can make the rule impractical
even while the risk guarantee holds.

## What if 80% is only marginal?

[Supplement plan](marginal-plan.md) · [Derivation](risk.md)

Assume one response per packet can be assigned before the random
order. Each defective packet has marginal flag probability at least
80%. Their failures can coincide. A common 20% outage already makes
a deterministic 5% rule guaranteed to certify a clean history impossible
on one panel. The sharp worst case can be worse than that outage.

| Design | Sequential under shared outage | Sharp sequential risk | Extremal flag totals | Repeated tail, sharp |
|---|---:|---:|---|---:|
| All dates | 21.35% | 29.96% | 25 or 78 | 69.50% |
| Without largest | 21.31% | 28.94% | 14 or 45 | 61.93% |

In the first row, mix totals 25 and 78 to average 62.4 flagged
defects. Choose the indicated number of defects uniformly. Each
defect is flagged with probability 0.8. The weak runs frequently
pass later looks even though they need not be entirely clean.
If dependence on position is also allowed with only an average over
a **full potential** audit, suppress flags through 148 or 141
respectively and always detect defects later. Sensitivity averaged
over positions exceeds 90% on both rosters while the actual rule
certifies falsely with certainty.

Two independent panels with **preassigned** answers can recover the
5% bound. Use separate random orders, independent response vectors
given the fixed completion and no communication. Both must certify.
Each has just two looks, zero flags by t or at most one by H.

| Design | Earliest t | H | Sharp risk together | Risk at t−1 |
|---|---:|---:|---:|---:|
| All dates | 129 | 954 | 4.9905% | 5.0178% |
| Without largest | 126 | 532 | 4.9821% | 5.0084% |

This costs at least 258 or 252 reviews for a certificate, potentially
on overlapping packets. The thresholds are minimal in this specific
family. Independent reviewers listening to the same incomplete source
may share blind spots. Separate orders alone cannot justify squaring
the risk.

## Ending the whole affected recording

[@egbred withdrew the advice to retain the other role](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254).
The [follow-up](cut-plan.md) removes all 34 late zeros too. The
listed excess and the minimum on both sides of each K stay unchanged.
The sampling fractions change. Use [the revised schedule](cut.txt)
for these designs under the original conditional sensitivity assumption.

| Starts | K | First looks at 0, 1, 2 flags | Repeated 5% tail | Sequential | Marginal sequential |
|---:|---:|---|---:|---:|---:|
| 2,829 | 78 | 146, 290, 369 | 30.809% | 4.969% | 29.973% |
| 1,563 | 45 | 138, 270, 342 | 26.656% | 4.928% | 28.938% |

Two independent panels with preassigned responses and the alternative
two-look schedule require 128 clean checks or at most one flag by
943 per panel, or 123 and 521 without the largest date. All primary
predictions held on this sensitivity run.

## Calibration on actual reviews and paired misses

How much does reviewer dependence cost? [This supplement](calibration.md)
compares two other designs. On 2,829 starts, if one panel stops
unresolved at the first flag, the smallest safe clean run rises
from 132 under full conditional sensitivity to 272 if only average
sensitivity among reached defective checks is bounded. In the
two-panel design, even independence of the two answers on every
individual defective packet leaves a risk of 5.026% at 128. Moving
the first look to 129 restores the bound. The [supplement plan](reached-plan.md)
and [whole-record sensitivity plan](cut-plan.md) were committed
locally in sequence after earlier results and before their respective
calculations. Both were published after scoring.

## Replay and credit

[Assayag, Gero, Paradise and Diamant, S19A](../../SOURCES.md#s19a-retagged-deployment)
via the Dominica Sperm Whale Project. Use the
[original CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
locally if authorized. Terms unclear. No source rows redistributed.
The [encounter register](../../tools/encounters.csv) is credited
to @ormeilu. Following [@egbred’s #4389](https://github.com/egbred/whales2human/blob/c31810c3b0220c3c21eae66557e46fc43b7c6f24/experiments/tag-off/late-codas.md)
the [plan](plan.md) cuts all 25 late ones in the affected recording,
splitting at each. This operational exclusion does not establish a
detachment time. The plan fixes both input digests.

From the repository root with Python 3.12 and NumPy 2.3.5 used for
the independent reverse calculation, set `source` to the local CSV.

```sh
python3 -IB experiments/audit-packets "$source"
python3 -IB experiments/audit-packets/decision.py
python3 -IB experiments/audit-packets/reached.py
python3 -IB experiments/audit-packets/paired.py
python3 -IB experiments/audit-packets "$source" --cut
```

Compare [results.txt](results.txt), [schedule.txt](schedule.txt),
[calibration.txt](calibration.txt) for the next two programs and
[cut.txt](cut.txt). The three standalone scripts use no CSV or NumPy. [The roster](roster.py)
requires the original counts before and after the late cut. The
[forward](packets.py) and [reverse](reverse.py) calculations share
that roster. [Separate checks](verify.py) include 222 direct small
cases, reverse allocation and independently computed first-passage
probabilities. Decisions use integers or fractions. Decimals round
only for display. No manual judgments.

The [initial plan](https://github.com/weals-theater/whales2human/blob/b1f6551717c0d907dc21574312bab981ee4df44e/experiments/audit-packets/plan.md)
was public before the primary scoring. The marginal supplement was
committed locally after preliminary K values and before calculating
the stopping probabilities. Its publication came after scoring.

No measured sensitivity or validated omission cap enters the design.
Common timing, pooled callers, overlapping signals and omitted whole
blocks remain possible. See [the chance guide](../../theories/current/chance-summary.md),
[#4407](https://github.com/DenisSergeevitch/whales2human/pull/4407)
and the population question in
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
A fixed-list excess cannot establish a latent transition law, the
experience of a listener or a response to an earlier coda.
