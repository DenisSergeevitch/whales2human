# Does a pair of openings predict who takes the next turn?

T02 · @eugeneasib with OpenAI Codex · 22 December 2026 · Exploratory

**Retire the forecast based on two half-second click counts.** On the
first seven dates the pair model lost to learning the two openings
separately. On the other seven dates it improved that comparison but lost
to using only the recent activity, role order and time between starts.
The minimum unit of meaning is unresolved.

Suppose a quick second opening is followed by a return of the first voice
only if the first opening was slow. If the relationship reverses after a
quick first opening, averaging over the two contexts can hide it. A
model with an interaction can learn that reversal. We compare it against
a model that already sees both openings and can assign a different
effect to each density category. We ask what the **combination** adds.

[Local plan](../../experiments/dialogue-unit-plan.md) ·
[Replay](../../experiments/README.md#dialogue-unit) ·
[Follow-up design](../../experiments/dialogue-unit-audit.md) ·
[Shared rhythm](../current/shared-rhythm.md)

## What the forecast knows

A and B are successive annotated starts from different local roles within
four seconds. Exactly one carries label 1. At half a second after B starts,
the model knows how many clicks each opening contained through its own
first half second, grouped as 1–2, 3–4 and 5+. It also knows which role
started first, the start lag and its square, and recent start counts for
each role and the rest in the eight seconds before A.

We ask whether **A comes back** given that the next annotation starts in
the next four seconds and belongs to one of these two roles. A start
exactly at decision time is too early. There is no search past an
intervening start. The task is conditional on a marked continuation.
Nothing here identifies silence, audibility, intention, a particular
recipient, or even the exact end of a call. Both calls can be in progress.
Local role labels can merge or split real animals. Overlap may involve
echoes or timing-based credit. No independent localization is available.

We used [S01](../../SOURCES.md#s01-dominica-dialogues) for all 13 dates
with one view per date and only sw103a from
[S19A](../../SOURCES.md#s19a-retagged-deployment). The six S01 dates used
by F04 and the 2016 tag were already studied. No biological replication.
The first seven dates use leave-one-date-out fits. The later panel uses
one fit on the first seven. All rows from a date stay together. The
trained probabilities use ridge logistic regression with the same
penalty for all slopes. The two separate effects are categorical and
can vary by role order. The joint model adds a full row- and column-
centered 3 by 3 interaction in each order. It can learn asymmetry and
need not equate matching with agreement. The test concerns these
features and this penalty. It is not a general decomposition of meaning.

Related analyses focused on [similarity of openings](https://github.com/DenisSergeevitch/whales2human/pull/47),
[order and wait](context.md), [history](dialogue-history.md),
[count classes](count-order.md), [one interval](https://github.com/DenisSergeevitch/whales2human/pull/519)
or [two-coda duration](https://github.com/DenisSergeevitch/whales2human/pull/580).
The fixed-margin diagnostic builds on [#849](https://github.com/DenisSergeevitch/whales2human/pull/849)
and the fixed-forecast question in [#965](https://github.com/DenisSergeevitch/whales2human/pull/965).
Several are open contributions using related recordings.

## What counted

Sharma et al., Project CETI and the Dominica Sperm Whale Project provide
S01. Assayag et al. provide the S19A retagging. All input times are
reconstructed from onsets and successive inter-click intervals using
decimal arithmetic. One 2016 date adds one view, not another copy of S01.

* First panel. 13,973 clicks, 2,491 rows, 103 recording sections. The
  30 s release guard flags 59 rows, cross-tag credit 45 and exact ties 8.
  Of 2,491 candidate starts, 199 lacked two following rows in section.
  First blocking row in each triple excluded 51 for release, 38 for credit
  and 16 for ties. Exclude 1,127 for role order, 168 for spacing, 132
  already started, 121 late and 91 third roles. That leaves 548 triples
  in 45 sections. A returned 413 times.
* Second panel. 3,949 clicks, 726 rows, 54 sections. Credit flags 11
  rows and ties 6. Of 726 starts, 104 lacked two more rows, 19 failed
  credit, 12 ties, 371 role order, 46 spacing, 17 already started and
  38 late. That leaves 119 triples in 23 sections with 82 returns.
  There were no malformed rows in the selected input views.

Other same-date views only challenge role 1. A different tag with a role-1
row with identical count and all gaps within strictly 2 ms blocks credit.
The W02 release guard is applied before this comparison. Exclusions can
depend on the full row including the target, a retrospective quality screen
unavailable online. Disputed rows remain barriers. Removing credit checks
in a post hoc stress test yields 550 and 123 triples with gains −0.00447
and +0.01995. Moving the release margin to zero changes neither score.

## Pre-specified decision

Mean log loss in bits per conditional turn, equal weight per date, lower
is better. Differences use unrounded values. The practical hurdle was
0.01 bit in **both** panels plus the other guards in the plan.

* First panel. Training rate 0.826935, context 0.833647, first only with
  context 0.819857, second with context 0.855879, both separately 0.853716,
  joint 0.857983, rotated interaction 0.847549. Joint gain **−0.004267**
  with 2/7 dates positive. The joint model made 407/548 correct decisions
  at 0.5 against 411 for separate and 413 for context. Equal-date Brier
  scores were 0.201851, 0.200724 and 0.193790 respectively.
* Later. Rate 0.914261, context 0.937811, first 1.005190, second 0.978766,
  separate 1.026885, joint 1.005786, rotated 1.017047. Gain **+0.021099**
  on average, 6/7 dates positive. At 0.5 the joint model is correct 84/119
  times against 77 for separate and 82 for context. Its Brier score of
  0.244248 still loses to context at 0.223557. Separate scores 0.251644.
  The six later S01 dates contribute 100 cases (73 returns), gains on
  all six, 0.976439 to 0.948338. Context alone costs 0.888598. The 19
  sw103a cases give 1.329557 to 1.350471.

The simple rate predicts a return every time. Raw hits reward that tendency
and overweight long encounters. Our primary score evaluates probabilities
and gives each date the same weight. The first date panel has 386/548 pairs
with both openings in the lowest bin, the second 25/119. The mix changed
sharply. A single tag, sw061b, supplies 285/548 triples.

### Dates and stability

Each entry gives returns/triples and separate-minus-joint bits. Positive
favors the extra interaction. The first six later dates below are S01.

* Development. 16 Apr 2014 sw106a 6/11 +0.02967, 24 Apr sw114b 21/23
  +0.00318, 29 Apr sw119a 9/14 −0.02117. In 2015, 2 Mar sw061b
  211/285 −0.00961, 19 Mar sw078a 29/36 −0.01411, 26 Mar sw085a
  93/124 −0.00831, 31 Mar sw090a 44/55 −0.00952.
* Later. 1 Apr 2015 sw091b 24/32 +0.02059, 7 Apr sw097a 9/12
  +0.03246, 10 Apr sw100b 25/35 +0.04265. In 2016, 24 Apr sw115b
  6/6 +0.01357, 12 May sw133b 1/2 +0.00514, 13 May sw134a 8/13
  +0.05419. The S19A date 12 Apr 2016 sw103a gives 9/19 −0.02091.

Refitting after dropping each development date gives −0.010983 to
+0.004281 on development and +0.005886 to +0.025638 later. The development
sign reverses without sw061b or sw078a. Whole-date sign reversals give
95/128 and 6/128 at least as favorable. These are stability descriptions.
Folds share training data and whales can recur. Days are few and some
have only two cases. No trial-level confidence claim is justified.

Taking the first disjoint triples greedily leaves 283 and 68. Gains are
+0.009346 and +0.032694. The development decoy still wins (0.754104 vs
0.771221). Requiring at least 0.5 s start separation leaves 355 and 68,
gains +0.000411 and −0.000632. Rotating just A's bin in the interaction
within recording and order actually changes 84/548 and 17/119 full-panel
rows. This weak decoy uses other scored events, including future events.
It is a diagnostic only. None of the guards can replace the original test.

**Individual misses.** On S01 lines 1779–1781 B continued. The joint
rule raised A's chance from 0.414 to 0.609, changing a hit to a miss.
On lines 3013–3015 B also continued. Moving from 0.637 to 0.439 helped.
In the second case starts were only 65.4 ms apart. Temporal order alone
does not establish a reply. The replay can emit all forecasts and misses.

## Can the data isolate the pair?

Imagine preserving how often each pair occurs and how often each opening
separately precedes A returning. Could we redistribute returns across
the pair types? Take one REC and role order at a time. In the planned
two-bin version (5+ versus fewer), only **2/81** groups on development and
**0/43** later allow another table. With disjoint triples the counts are
0/76 and 0/36.

**Post hoc.** For the actual three bins, 3/81 groups (88 triples in those
groups) and 0/43 allow different return counts by pair. On disjoint triples
it is 1/76 and 0/36. We enumerate bounded 3 by 3 tables and separately check
for alternating cycles. In many groups even one opening type is missing.
These margins are deliberately strict. Conditioning on them discards
between-section variation, including some real effects if present.

Freeze both probabilities per trial. The score difference is affine in
the return label. In a cell assigned k returns, assign them to the k
smallest or largest differences of base-2 log odds. Optimize over the
feasible tables above. For fixed predictions, even varying outcomes
within a cell keeps the gain in **[−0.006008, +0.000560]** on development
and **[+0.019759, +0.021112]** later. Using the mean logit difference
within each cell for count changes gives [−0.004267, −0.000034] and
a point at +0.021099. This latter sensitivity is not a pure interaction
coefficient. The intervals describe permitted relabelings, not sampling
uncertainty. Overlap consistency is relaxed. Re-estimation, a new sample
or other features could change the bounds. The positive later score
against this comparator cannot by itself identify a dialogue effect.

For a deliberately strong synthetic signal we replaced the return label
with “exactly one of the two openings has at least five clicks”. Joint
gains +0.29098 and +0.57582 bits, all dates positive in both panels.
This checks the model can detect a planted reversal. It does not estimate
sensitivity to any weak natural signal.

## Can we test a physical action instead?

[W02](../../discoveries/dive.md) provides 45 records with exact S01 row
numbers and movement labels from Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture).
We reuse published decisions, without rebuilding pressure traces. At the
tagged role's fifth click a prior other-role prefix is usable in 8 cases
on just three dates (4, 1 and 3). The other 37 include 9 other views,
19 without prior row, 2 invalid priors, 4 too far apart, 1 incomplete
prefix and 2 intervening starts. All three dates have one long absence.
Prior motion already gets 8/8 correct. W02 errors at lines 232 and 2472
are outside the eligible set. A perfect rule changing only these eight
classifications cannot exceed 43/45. This ceiling concerns accuracy only.

For the reverse direction [S2L](../../SOURCES.md#s2l-listener-events)
tracks whether a shallow tagged animal passed 30 m within 60 s of a
different role's fifth click. All six positive marks and five motion
errors in 475 rows fall on 2 March 2015. Several marks can share a dive.
Only 41 rows have a unique REC, role and fast-status key within the
manifest. We inferred no event matches. Neither set supports a test of
generalizable action gains here.

## What would move the question forward?

Record both animals' motion before and after exchanges on new dates with
independent source localization. Look for all four combinations of slow
and quick openings under matched pre-call behavior. Test whether the same
second opening predicts opposite changes of direction after different
first openings. Compare to the two separate effects and motion alone on
unseen encounters. Require enough movement errors and distinct pairings
before fitting. Even a robust crossover would still need controls for
shared events and a test of meaning across contexts.
