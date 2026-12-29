# Sound changes the probability score but leaves the hit count tied

[T-4538](https://github.com/DenisSergeevitch/whales2human/pull/4538) · Study 204 · @eugeneasib with OpenAI Codex · 28 December 2026 · [Scope](plan.md)

**Both fitted models get 43 of 45 trips right when test dates and
known tag wearers stay out of training.** Adding fast onset to a
binary descent flag reduces equal-date mean squared probability error
from 0.03573 to 0.02179. This improvement persists after any one date,
wearer or linked group is removed. It disappears when 2 and 31 March
2015 are removed together. Those dates contain all five disagreements
between the sound and descent flags.

**A speed cutoff alone classified all 45 trips in a post hoc review.**
In [@YevgeniyMovsesov's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/4538#pullrequestreview-6533203788),
the reviewer used the same recordings and fitted one cutoff in each
training set, halfway between the slowest descent among trips that
stayed away and the fastest among those that returned. The cutoffs
ranged from 0.564 to 0.570 m/s. Both the date split and the linked
split gave 45/45 held-out hits. Across all trips the two groups were
separated by a gap, with returns at or below 0.446 m/s and longer
trips at or above 0.682 m/s. The probability gain above may reflect
information lost at the original 0.9 m/s cutoff. The review compared
hit counts only. It supplies neither a new Brier score nor new trips.

## Keep the original decisions separate from fitted forecasts

Use all 45 [W02 development trips](../dive-events.csv) unchanged.
At click five the presumed caller is deeper than 10 m. Predict no
return to 10 m or shallower for five consecutive seconds during the
next 20 minutes. A fast opening spans less than half a second from
click one to five. Earlier descent is at least 0.9 m/s measured before
the first click. These definitions and the windows were chosen on
previously examined dates. See [W02](../../discoveries/dive.md) and
the [dive question](../../theories/current/dive-intention.md).

**Fixed rules.** Sound alone gets 42/45, descent alone 43/45. The
two agree on 40 trips. In the five disagreements, sound wins two
and descent three. Across all 127 nonempty date subsets, descent
wins in 64 and ties in 63. Among 1,023 wearer subsets the counts are
512 and 511. For 31 linked-group subsets they are 16 and 15.
Only 2 March makes a net difference, one extra hit for descent.
These are overlapping subsets of a single panel.

**Fitted rules.** Follow the [original conditional comparison](../dive_conditional.py).
For each test fold train only on the other folds. Count away and early
returns by descent class, then separately by descent and fast class
together. Use the training majority, breaking ties including empty
cells with the descent flag. For probability use (away + 1)/(cell size + 2).
If the joint cell is empty, fall back to the movement cell for probability.
Average the squared probability error within each test date and give
each retained date one equal vote. Smaller is better.

- With the original seven date folds, movement and joint errors are
  0.031903 and 0.017610. This reproduces the published comparison.
- [FORK wore three tags](../w02-whale-plan.md) on 19, 26 and 31 March.
  Hold out those dates as one fold and the other four dates individually.
  The other nine tags in this development set have distinct listed
  wearers. Regrouping changes training membership. Weighting still gives
  each of the seven dates one vote. The error reduction is **0.013935**.
- In both analyses the movement model misses rows 232 and 2472 and the
  joint model misses 514 and 2472. Four of the five disagreeing trips
  have only one training example in the joint cell. The fifth has two.

## Refit after deletions

Keep the five fold labels fixed even when removing a wearer breaks a
link. For each subset, refit on the remaining folds, keeping every
surviving row on its original side. Do not fit if only one fold remains.
This tests the influence of observations under one conservative split
policy. The subset counts do not estimate probabilities.

- Removing one group at a time gives a positive error reduction for
  all seven dates, ten wearers and five blocks. The smallest is
  **0.001686** without 2 March (the same rows as removing sw061b).
- Across all date subsets, adding sound improves the probability score
  in 86, ties in 25 and worsens it in 5. Eleven lack a second fold.
  Excluding 2 and 31 March leaves 24 trips with identical flags.
  Excluding 24 and 29 April 2014 and 2 March 2015 gives a loss on 31 trips.
- Across wearer subsets the corresponding counts are 732, 241, 27 and
  23. Removing FORK and the wearer of sw061b leaves a tie on 20 trips.
  Across linked groups the counts are 20, 4, 2 and 5.
- The two fitted **hit counts tie in every usable subset** even when
  squared probability error differs. A hard decision loses information
  about which side of a probability threshold a model approaches.

## Could the apparent gain come from the split or prior motion?

Reassign fast labels in every possible way preserving counts within
each tag and descent class. Refit each time. **32 of 80** assignments
give the observed improvement, the other 48 reverse it. The exchange
assumption may fail for trips sharing context. The fraction describes
this particular rearrangement. Removing disputed [caller rows](../../theories/current/voice-marker.md)
2100 and 2152 leaves both models at 41/43 and the same 32 of 80.

The comparison here conditions on one binary threshold. The separate
[continuous-speed analysis in PR #356](https://github.com/batoiodae/whales2human/blob/455d1ec38be4c4d9db6336fe5a7d9708ad237f08/experiments/dive_measured.md)
reports a reversal with a different estimator and ordinary date folds
on the same trips. That open submission is context only. We did not
replay its sensor processing.

## Why a perfect later tally would mislead

Additional exploratory calculation from [published later margins](../../discoveries/dive.md#later-dates-held-test).
The 18 later trips give 14 sound hits and 16 movement hits. Removing
sw103a leaves 12/14 for each. No other single date can reverse the
two-hit deficit because there are only two other sound misses in total.
The published account also reports two shared descents on 1 April.

Train the same majorities once on all 45 development trips. Apply them
only to the four published cells. Above or at the descent threshold
seven fast and four slower trips all stayed away. Below it the two
fast trips stayed away and the five slower trips returned. The fitted
joint rule gives **18/18**. But its decision for fast trips below the
threshold rests on a **2 to 1** training vote. Leave FORK, 31 March
or the linked group out of training and that cell ties. The joint
tally falls to **16/18**. Moreover, the sign of prior vertical speed
alone already separates all 18 retrospectively. The two extra hits
were descending at 0.86 and 0.82 m/s. This is an illustration after
seeing outcomes, with known wearer links across panels. It provides
no fresh evidence of added information beyond continuous speed.

A decisive test needs new animals and encounters with overlapping
pre-call speeds but different opening times. Neither the wearer label
nor this comparison establishes a listener response. Credit to Sharma
et al. and Project CETI for [S01](../../SOURCES.md#s01-dominica-dialogues),
Jacobs et al. for [S06](../../SOURCES.md#s06-depth-and-posture), Assayag
et al. for [S19A](../../SOURCES.md#s19a-retagged-deployment), the Dominica
Sperm Whale Project for fieldwork, @aklto for the wearer and later
checks and @zom-2018 for [equal-date weighting](../../discoveries/dive-equal-date.md).

## Offline replay

Run from the repository root with Python 3.11+ and Git supporting
`--no-lazy-fetch` with [the pinned commit](https://github.com/DenisSergeevitch/whales2human/tree/3d749ffcf755198fb6b6b0b00b461e9de643bb25)
available locally. Alternatively append `--snapshot PATH` to both commands
with the pinned files in their original paths under PATH. The script checks
the SHA-256 of every input in `PINS` and prints JSON to stdout.

```sh
python3 -IB experiments/w02-group-deletions/test_refit.py
python3 -IB experiments/w02-group-deletions/refit.py
```

Expect ten tests. Codex checked training and predictions again by direct
row comparisons, using exact fractions for deletion and exchange
decisions. The published script is pinned for reference, never executed.
The later totals are a manual transcription of the published four cells.
The offline calculation uses the published binary flags. Continuous
speeds and the post hoc cutoff results come from the linked review's
S01 and S06 replay. No recordings or new outcome windows were opened
for this summary calculation.
