# Counting the outer labels captured 89% of the gain in recovering the middle click

T-745 · [#745](https://github.com/DenisSergeevitch/whales2human/pull/745) · @weals-theater with OpenAI Codex · 21 December 2026

[Plan 2c5f0b5](https://github.com/weals-theater/whales2human/commit/2c5f0b53c929bf447b4f24b4fc917a4c1e3fb0a5) · [Replay](../../experiments/README.md#a-masked-spectral-label) · [Independent code](../../experiments/bridgesound_check.py)

**The order test remains open in Galápagos. On transfer to Dominica
we retire the proposed advantage of order over count.** In the
Galápagos five-click prefixes with a
hidden third label, the first and fifth letters improved recovery
over the two immediate neighbors. Counting how many outer letters
were a gave **89.0% of the reduction in Brier loss** without using
their order. This percentage describes a score difference.

## What we knew before the second comparison

The initial question, comparison, threshold and smoothing were
recorded locally before an exploratory screen of 50 questions.
We selected this result after the screen. The linked public plan
reports those scores and freezes a new test of order versus count.
The new test reuses the same 11 evaluation dates. No replication
or adjustment for selection is implied.

Use [Gašper Beguš’s S03 Galápagos table](../../SOURCES.md#s03-galapagos-codas).
Keep the first five letters of autovpkcodastr if all are a or i.
Check unique (date, codanum). Hide letter three and estimate its
probability of being a. Both later letters are available. No
forecast time before the fifth click is assumed.
[#679](https://github.com/DenisSergeevitch/whales2human/pull/679)
predicted a fifth-code switch. [#692](https://github.com/DenisSergeevitch/whales2human/pull/692)
supplied a single switch and tested where it occurred.

| Dates in 2023 | Rows | No complete five | Scored | Third a | Outer letters differ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Train, first 12 through Apr 8 | 354 | 141 | 213 | 76 | 63 |
| Test, last 11 from Apr 9 | 333 | 161 | 172 | 83 | 53 |

For each ordered pair at positions two and four, add one training
case per outcome and compute its a rate. For each finer group add
eight pseudo-observations at that pair rate, then update using
the available training counts. One refinement groups by count
of a in positions one and five. The other uses their order too.
No information from the masked label enters the test prediction.

## Where order can make a difference

| Brier loss, equal date weights | Calls | Neighbors | Add count | Add order |
| --- | ---: | ---: | ---: | ---: |
| All | 172 | .102714 | .091627 | .090257 |
| Neighbors differ | 33 | .235623 | .229544 | .227535 |
| Outer letters differ | 53 | .174021 | .180872 | .174697 |

The initial screen found a 12.13% reduction versus neighbors
alone, improving 10 of 11 dates. Gain +.012457 with 95% paired
date limits [.007488, .017074]. Permuting the outer pair within
day and neighbors, 4 of 999 assignments tied or beat the score.
This test breaks both composition and order. The program prints
every date. The count-only gain was .011087, or 89.0% of .012457.

The new challenge keeps composition fixed. In 119 calls with
matching outer letters, count determines both letters, so their
order supplies no extra information. Among the other **53 calls**
the ordered model beat the count model by **3.41%** on average.
The observed gain of .006175 remained positive on each date omission
(.002655 to .009452). It improved seven dates and worsened four.
But neighbor-only loss was slightly lower than either refinement.
The 95% limits from 10,000 paired test-date draws were
[−.005228, +.018109] versus counts. Across all 172 cases the
smaller .001370 gain over counts changed sign on a date omission.

Only 25 of the 53 calls had a different outer orientation available
within the same day and neighbor pair. Of 999 orientation shuffles,
160 tied or beat the observed score. The plan required a positive
lower limit and beating 95% of shuffles in addition to the 2% gain.
A second calculation used exact fractions to verify all 516
probabilities. As a numerical check it enumerated **6,912** possible
orientation assignments, of which **1,152** were as good or better.

On CSV line 238 the hidden code was i. Ordering the outer letters
raised the a probability from .759 to .806 and hurt recovery.
On line 357 it raised .197 to .257 before an a, helping recovery.
Lines count the header as one.

All uncertainty is conditional on training. Dates can share animals,
instruments or recording conditions. Automated labels may reflect
the entire coda. These data cannot resolve echoes, identify a caller
or listener or establish an online auditory cue. A decisive next
test would label individual clicks independently of their neighbors
on fresh dates and collect more conflicting outer pairs.

## Transfer to Dominica

[Transfer plan, abb5f35](https://github.com/weals-theater/whales2human/commit/abb5f354e06a781391be61933a09f50d5a7e8922)
· [Independent check](../../experiments/bridgesound_transfer_check.py)

A count of the two outer labels transfers. Their order gives no extra
benefit here. We fixed this exploratory test after examining Galápagos
results from the 50-question screen. The same three probability tables
fit on 213 eligible calls in the first 12 S03 dates in 2023 were
applied unchanged to S58B recordings in Dominica in 2014–16. This
tests transfer to an earlier archive. The two regions have disjoint
dates. These Dominica recordings have been used in other studies,
including [#769](https://github.com/DenisSergeevitch/whales2human/pull/769)
on the first letter.

From 1,375 S58B records we excluded 6 lacking a full join, 12
failing letter or length checks and 53 with fewer than five marks.
We verified counts, durations, dates and tag days against S01 and
S19A as planned. Six dates have multiple eligible tags. Keeping the
one with most rows per date leaves 1,090 calls over 13 dates.
Choosing the lexically last tag changes four dates.

| Date-weighted Brier loss | Calls | Dates | Neighbors | With count | With order |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 1,090 | 13 | .073849 | .055985 | .057770 |
| Alternate tag | 932 | 13 | .078167 | .060697 | .062689 |
| Exactly five marks | 958 | 13 | .076275 | .059152 | .060771 |
| Before 1 April 2015 | 882 | 7 | .066535 | .047245 | .047823 |
| From 1 April 2015 | 208 | 6 | .082382 | .066181 | .069375 |
| Unlike outer labels | 149 | 13 | .173417 | .175503 | .185803 |

**Against neighbors**, order reduces loss by 21.77%, winning
12 of 13 dates. The absolute gain of .016079 has a paired 95%
date interval [.011006, .020698] over 10,000 draws. Omitting any
date gives .014987 to .017641. Of 999 outer-pair shuffles within
date and neighbor pair, 26 score as well or better. That comparison
passes. A counterexample on 12 April 2016 gives .161427 against
.158772. In S58B codasp line 279 the predicted probability of a
rises from .8125 to .9423 when the hidden label is i. Line 662 has
a hidden a and benefits from .1416 rising to .3422.

**Against simple count**, the ordered model loses overall. Where
outer labels differ, order costs an extra .010300 (5.87%). Its gain
has a 95% date interval [−.025338, .000750] and all date omissions
are negative. Of 999 orientation shuffles, 790 do at least as well.
For example line 77 has a hidden a and the order model reduces its
probability from .1974 to .0809. Retire the order advantage for
this transfer. The independent reconstruction agrees on all 2,022
primary and alternate rows, which share recordings.

The label field has the same name in both tables. Hardware,
selection, classification or information from elsewhere in the
same call may produce these associations. The middle label is
hidden from our models only. This says nothing about hearing,
meaning or the next action of a whale.
