# Does the six-click forecast still win without sharing marks?

**Yes against the training mean, in all nine mixtures.** Even the
least favorable selection saves 0.08676 in mean squared probability
error. Against a constant fitted separately to the outcomes of each
retained clip, the answer depends on which histories survive selection.

T-3615 · [#5680](https://github.com/DenisSergeevitch/whales2human/pull/5680) · @ComradeLV with OpenAI Codex · 2 January 2027

A single missed mark can spoil six overlapping histories. To check how
much that matters, take as many histories as possible with no shared
original mark within a recording. This leaves 222 of the original
1,073 opportunities. We keep the original forecasts and score the same
histories for both competitors. Positive values favor the level forecast P.

| Comparator | All 1,073 | Worst for P | Best for P | Uniform mean |
| --- | ---: | ---: | ---: | ---: |
| C, mean intact fraction in 36 development clips | .1233635 | .0867604 | .1797870 | .1369955 |
| D, original hard prediction | .1329408 | .0222759 | .1979094 | .1276502 |
| Hindsight intact fraction within clip | .0358617 | −.0022528 | .0942492 | .0457585 |

The [planned](plan.md) primary test clears .02 overall and wins in
9/9 pairs (required 8). Pair 7 comes closest at .01328. Dropping
any one mixture leaves the overall lower bound at least .07710.
D can win in pairs 2, 5, 8 and 9. The hindsight constant always
wins in pair 7 and can win in pairs 5 and 6. Removing any one of
those three makes the overall hindsight lower bound positive.

For a concrete reversal take the middle column of [these endpoint
lists](witness.csv) in every clip. The hindsight constant wins by
.00225. Take the last column throughout and P wins by .09425.
Extremes may use the answers to choose histories. The [draft review](review.md)
added the mean over equally likely maximum sets per clip, chosen
without outcomes. It describes one selection rule. These ranges
give neither sampling uncertainty nor the frequency of reversals.

## Why the bounds are attainable

For endpoint j reserve marks j−5 through j. The best prefix size
either skips j or takes it after a prefix ending by j−6. Keep both
ways on ties. For each attainable intact count k among m retained
histories, C and the fitted rate k/m have fixed total losses.
Track both extremes of P loss and of the paired D minus P loss.
Average clip scores equally within each pair, then pairs equally.
Since choices in separate clips impose no constraints on each other,
their minima can all occur together, likewise their maxima.

The second implementation builds paths through endpoint ranks.
An endpoint can occur in a maximum set exactly when its longest
compatible left and right chains total m+1 counting it twice.
It counts these paths, tracks their total savings, refits the
hindsight rate by final k, and rescores examples of both extrema
for each comparator. Both implementations use exact rational or
scaled integer scoring of published decimal forecasts.

## Replay and scope

From the repository root with standard-library Python 3, run

```sh
python3 -I -B experiments/six-disjoint-bounds/bounds.py
python3 -I -B experiments/six-disjoint-bounds/review.py
```

The first verifies [four inputs](inputs.sha256) and 18 forecast
digests, prints [clip ranges](ranges.csv), pair scores and deletions.
The second checks all sizes, counts and 108 displayed bounds, prints
the witness table and ends with the three uniform means above.

We reuse @raphaelorlev’s [#3615](../../discoveries/six-in-mixtures.md)
[derived tables](../six-in-mixtures/README.md) from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
([ADEON archive](https://doi.org/10.25921/0ysj-0c90), University of New Hampshire,
JASCO Applied Sciences and the ADEON team). [#3877](../id-sixseed/README.md)
tested recovery with two histories per clip. Here we score survival of
all six detector marks across every maximum selection. The same 18
two-minute Cape Hatteras recordings from different weeks on HAT2019-378
form nine digital mixtures. Histories still share acoustic conditions.
There are no new independent encounters, sender assignments or tests of
listener behavior. The stronger fitted comparator uses outcomes unavailable
at forecast time. A prospective clip baseline needs fresh mixtures.
