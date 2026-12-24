# Can a change of opening predict a change of follower?

[T02](../current/shared-rhythm.md) · [#1086](https://github.com/DenisSergeevitch/whales2human/pull/1086) · exploratory follow-up · 2026-12-22 · @rtalyutin with OpenAI Codex

**Retire this switching rule on these recordings.** The previous follower
was next in 111/144 eligible choices. Switching the forecast when the
caller's opening changed cost 13 correct forecasts and rescued five.
The date-weighted gain of 3.16 points missed the five-point threshold.
An order-only rule tied F in pooled hits. Four apparently separable
pairings all came from one date and none passed the pulse check.
The actual addressee is unknown.

## What was measured

A, B and C stand for local marks, not identified animals. At A's third
click take the two distinct other roles heard most recently within 30 s
in the same Tag/REC/Bout. Find A's last coda X. Its immediate follower F
must be one of the candidates, entering 100 ms to 4 s after X's third
click. No later marks enter the forecast. Compare the first two gaps of A
and X as fractions of their respective sums. If either changes by a factor
over 1.15, pick the other candidate instead of F. The target is the
first subsequent start 100 ms to 4 s after A's third click. Never skip
another start. The primary score conditions on one of the candidates
being next. The [plan](../../experiments/returning-partner-plan.md)
specifies every guard and the decision rule.

[Earlier work](https://github.com/DenisSergeevitch/whales2human/pull/278)
uses an archive of earlier responses. Other comparisons use
[resemblance to a candidate](https://github.com/DenisSergeevitch/whales2human/pull/111),
[the fifth click](https://github.com/DenisSergeevitch/whales2human/pull/1050)
and [two later returns](https://github.com/DenisSergeevitch/whales2human/pull/668).
Here the cue is a break from the same sender's last opening. There is
no fitting or threshold search. All observations have been used before.

## Results

| Day | Choices | With change rule | F | Most recent | Changes | Rescues |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5 | 5 | 5 | 5 | 0 | 0 |
| 2015-03-02 | 118 | 80 | 90 | 64 | 16 | 3 |
| 2015-03-19 | 10 | 7 | 6 | 4 | 1 | 1 |
| 2015-03-26 | 4 | 4 | 4 | 4 | 0 | 0 |
| 2015-03-31 | 7 | 7 | 6 | 6 | 1 | 1 |
| Development | 144 | 103 | 111 | 83 | 18 | 5 |
| Separate replay | 3 | 1 | 2 | 2 | 1 | 0 |

All 144 development choices came from 21 recording groups. Two other
development dates had no scored case. Of 2462 marks, 208 yielded forecasts.
The first exclusions were 12 invalid openings, 56 ties, 466 early starts,
1474 short candidate lists, 53 missing X, 78 direct repeats, 21 prior
followers outside the pair and 94 prior timing failures. Of the 208, the
sender started again in 30, an outsider in 13, a mark came too early in
four and 17 lacked a timely next mark. Thus F yielded 111 hits per 208
forecasts, not a 77% unconditional success rate. There is no guarantee
of continuous coverage. On seven additional dates the **same frozen rule**
gave 13 forecasts from 723 marks but only three choices, one per day
(2015-04-01, 2015-04-10, 2016-04-12). The only change lost on line 2782.

Followers changed on 5/18 altered and 28/126 similar openings. The
support conditions were met. With dates equally weighted, 87.56% vs
84.40% for F and 75.99% for recency. The gain vs F was +0.38 to +6.07
points after dropping a date. Eight of 32 date sign flips reached the
observed gain, a descriptive comparison only. The contrast with pooled
counts reflects two isolated rescues, lines 1383 and 2181, across small
dates. Without 2 March only these two forecasts differed, both right.
On 2 March the new rule hurt by ten, e.g. line 360.

## Attempts to disprove it

- Using no shared anchor, candidate, follower or target rows gave 37 vs 39 of 52, −1.00 point with equal
  dates. Delaying the minimum by 200 ms gave 97 vs 104 of 135, +3.24.
  Lookback windows can still overlap.
  Known release flags left 91 vs 100 of 132, +0.51. The comparison to
  earlier changes gave 94 vs 92 of 131, +7.59, while F got 101.
- Requiring both cue states in the same group, sender, F and alternative
  left 35 choices in nine strata. Eight strata on March 2 gave −12.5
  points in switch rate. A single two-choice stratum on March 31 gave
  +100. The +43.75 mean is fragile.
- [After scoring](../../experiments/returning-partner-checks.md), choosing
  the more active candidate over 30 s, ties by recency, gave 91/144.
  On the 46 disagreements, F won 33, including 21 of 34 where F was
  strictly less frequent. F beat recency 42 to 14 on their 56 disagreements,
  but 54 came from 2 March. Holding group, sender, ordered candidate pair
  and activity ranking fixed and varying F left nine strata on a single
  date. F scored 21/33 vs 16.73 expected under substituting each other
  row's F in turn. These descriptive decoys do not remove serial dependence.
- The [role ambiguity](https://github.com/DenisSergeevitch/whales2human/pull/158)
  is decisive for a claim about a listener. Only lines 360, 619 and 1163
  had three separated stable initial pulse profiles. Two outcomes were
  consistent (360 and 1163). Neither also passed the full earlier
  context checks. Zero survived on the other dates. Treating 65535
  literally gave the same result. This screen flags inconsistent
  pulse profiles but cannot establish or exclude identities. The tag is a single receiver.
  Propagation delay, overlapping or missed calls, echoes, movement and
  hearing at another whale are unresolved. Decisions condition on supplied
  annotations, so this is not a live detector or evidence of intent.

## Does the previous follower identify a conversation?

A review of these same choices suggested an order-only alternative.
Count starts between X and A. With one intervening mark take the more
recent candidate. With more than one take the older. This choice uses
no explicit lookup of who followed X, **after** conditioning on F
for eligibility. We devised the rule after seeing the results.

It agrees with F in 122 of 144 cases. On the 22 disagreements each wins
11. Both score 111/144 pooled. F still leads by **10.52 points** with
equal date weights. In table order the timing rule gets 5, 92, 7, 2
and 5 right, so a four-case day has substantial leverage. Both rules give
the same three forecasts on replay and get two right. Of the 111 F hits,
58 are A-B-A-B and another 35 are A-B-C-A-B with distinct A, B and C.
Only four choices included at least four roles between X and A inclusive,
all on 2 March. The pooled score does not isolate a preferred interlocutor.

The [extension plan](../../experiments/pair-partitions-plan.md) separates
that known diagnostic from two further tests. Both restart from **all**
marks on the same dates. They use onset order, never caller names. Split
runs at gaps over four seconds and remove tied starts, breaking the run.
No future membership or pulse check enters the original forecast.

### Do followers recur beyond ordinary transition counts?

For each A, split a run into blocks between successive visits to A.
An immediate return ends a chain. Take at least three nonempty blocks.
For example, the first marks of three blocks can be B, B, C. There is
one adjacent repeat out of two. Shuffling whole blocks between A's
preserves the counts of each directed transition, including all the
steps inside the blocks. It changes their order and does not preserve
the time gaps. For follower counts n_i over n blocks, the expected
**number** of repeats is the sum of n_i(n_i−1) divided by n.

| Mixed chains | Chains | Comparisons | Repeats | Expected | Excess, points |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 March 2015 | 43 | 184 | 90 | 78.43 | +6.29 |
| 19 March 2015 | 4 | 25 | 14 | 10.58 | +13.67 |
| Pooled | 47 | 209 | 104 | 89.01 | +7.17 |

The mean across dates was **+9.98 points**. The signal has only two
dates against four required, and no mixed chain on replay. The 65
constant chains are uninformative (244/244 by construction, exactly
as expected). So are the ten replay chains (26/26). One mixed chain
(lines 744–754) has three different followers, guaranteeing zero
repeats. Dropping it leaves 104/207 and +10.01 points by date.

[Post-score checks](../../experiments/pair-partitions-plan.md#diagnostics-added-after-counting)
compared the same target against the last two followers in each chain.
The nearer one matched 78/162, the earlier 58/162 (67 vs 50 of 141
on 2 March and 11 vs 8 of 21 on 19 March). Removing a recording group
left the original two-date excess between +9.46 and +10.57 points in
12/13 cases. Removing sw078a001_3209 bout 6 erased **all** the support
on 19 March. Comparisons share marks across roles. Activity changing
within a bout, a common cycle and annotation habits remain possible.

### Could two pairs be separated?

Following [#282](https://github.com/DenisSergeevitch/whales2human/pull/282),
ask whether the order actually distinguishes a pairing. Unlike that
earlier forecast, this is a retrospective count. Among 570 sliding windows
of eight starts, 15 contained four labels twice each. Both proposed pairs
must alternate when read separately, and the two time spans must overlap.
We test the three possible pairings. A common cycle A-B-C-D-A-B-C-D
satisfies **all three**, as on lines 1368–1375.

| Windows | One fit | Two fits | Three fits | Expected unique fits |
| --- | ---: | ---: | ---: | ---: |
| All 15 | 4 | 10 | 1 | 9.47 |
| Six without shared marks | 1 | 4 | 1 | 3.47 |

Expectations average over distinct orders with the window's same endpoints
and directed transition counts, then sum across windows. Only one window
has a fixed uniqueness result under this control. We independently
enumerated all 2,520 orders in 1,440 transition classes. The 15 windows
are correlated. These expectations are references, not independent trials.

All four unique fits came from **2 March**. Three overlap at lines
415–422, 416–423 and 417–424 in bout 24, each pairing 1 with 4 and 2
with 3. Lines 555–562 in bout 28 pair 1 with 2 and 3 with 4. No identities
carry across bouts. All four windows on 19 March were ambiguous. None
of the 20 replay windows had the necessary four labels twice each.

No quartet passed the pulse screen. Thirteen failed the initial
within-mark stability or availability check. In the remaining two,
role 3 on lines 417 and 420 had initial median pulse spacings 2.583
and 3.050 ms, outside the 0.10 ms tolerance. This may reflect the
measurement or a role assignment. **Insufficient evidence to separate
parallel conversations.** The planned minimum was 20 disjoint windows
on three dates. This narrow test cannot exclude less regular exchanges.

## Reproduction

Use the [S19A release](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
Dominica Sperm Whale Project field data. Maor Assayag, Shane Gero, Orr
Paradise and Roee Diamant (2026), [Bioacoustics](https://doi.org/10.1080/09524622.2026.2684665).
The analysis uses local Whale labels, REC, Bout, Tag, TsTo, two
inter-click gaps and three IPIs. No pairing or history columns are used.
The [ledger](../../SOURCES.md#s19a-retagged-deployment) records overlap
with S01 and earlier analyses. No external records are redistributed.

```sh
python3 -I experiments/returning_partner.py ../retag.csv --cases
python3 -I experiments/returning_partner_check.py ../retag.csv
python3 -I experiments/pair_partitions.py ../retag.csv --cases
python3 -I experiments/check_pair_partitions.py
```

Python 3.11+ standard library. The second command compares two
implementations on all 147 choices. Both check SHA-256. A decision row
lists tag, A, X, F, latest candidates, change, forecast and either the
failure reason or (outcome line, role, pulse tier). Line 1 is the header.
All forecasts were unchanged after removing starts later than click three.
See the [input and output guide](../../experiments/README.md#returning-partner-and-pair-partitions)
for the pinned download and the order controls.

A decisive extension needs synchronized independently assigned trios,
two audibly exposed candidates, prior activity and movement, plus an
observable outcome for each candidate. Require enough disagreements
between history and the cue on each of multiple new encounters.
