# T-3891 · Checking which cuts through a sequence are allowed

[Result](../../theories/current/switch-cuts.md) · [Plan](plan.md) · [#3891](https://github.com/DenisSergeevitch/whales2human/pull/3891) · 27 December 2026

## Reproduce

Run at the repository root with Python 3.12, NumPy 2.3.5 and SciPy 1.17.0
as tested. Set D to a private folder with these two unchanged files.

* [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues)
  from Sharma et al. (2024), collected and annotated by the Dominica
  Sperm Whale Project, [release](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv).
* [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero,
  Paradise and Diamant (2026), [retagging](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  of overlapping recordings. Dataset rights are unclear. The repository
  contains only the analysis and aggregate results of this check.

```sh
export OPENBLAS_NUM_THREADS=1
E=experiments/switch-cuts
set -- "$D/sperm-whale-dialogues.csv" "$D/dswp-2014-2016-retagged-maor-2025.csv"
python3 -B -I "$E/score.py" "$@"
python3 -B -I "$E/support.py" "$@"
```

[Main output](output.txt) · [Post hoc support and all-voice check](support.txt).
[score.py](score.py) verifies the inputs, [#3074 crosswalk](../../tools/coda-pairs.md),
[#1632 attachment estimates](../behaviour-labels/deployments.csv)
and the two imported modules. At the [base commit](https://github.com/DenisSergeevitch/whales2human/tree/c52e04d8e6c0d67874aa8b9945a999988f58c2b1)
it calls @makifag's [loader](../agreement_scale.py) and
[step construction and fitting](../joint_switch.py). The new code
rebuilds the Bout and label joins and changes the randomization.
See the [plan](plan.md) for constants, exclusions and the score formula.

Of 3,840 S01 rows, 3,826 pass the count and positive-gap screens.
The original duplicate rule leaves 3,472. Of these 3,383 match S19A
by gaps and 89 use the old label with a question mark. The earlier
3,737 matches in [#3106](../listed-types/README.md) were counted
before removing repeats. Of 3,840 initial rows, 41 use the nearest
Bout span fallback. The type search crosses dates as in #3106.
The fit and the catalogue labels may use later information.

## Why the restricted draw is uniform under its assumptions

For one voice, close the label sequence into a ring. Its linear count
of changes is the circular count minus the indicator on the edge
just cut. At a new start with the same linear count, exactly the
same *physical edges* qualify again. Numbering positions from the
new start just relabels them. If the original position is uniform,
conditioning on its linear count makes it uniform over those cuts.
Draw positions even when several give identical strings. Independent
uniform starts across free voices give the product of these sets.
The allowed offsets themselves need not be closed under addition.

`allowed(x, "conditional")` gives the right shifts for a NumPy array
of labels. [The check](score.py) tests all cuts of all 496 binary
rings of lengths four through eight, including 2,024 re-indexings
at equal counts. Keeping one voice per file fixed conditions on its
realized cut. Moving it too requires an assumption about its origin
as well. None of these assumptions follows simply from a lack of
interaction. The timing and type of a call may have a common cause.

## A counterexample and a limit on what it means

Take four independent uniform starts of the ring 0011. Each has
probability 1/2 of the step pattern 010, meaning repeat, switch,
repeat. If all four have it, the true chance of a score this high
is 1/16. Moving **each** ring by a strictly nonzero offset leaves
only one of three offsets that retains 010. The reference tail
falls to 1/81. Exact enumeration rejects in 16 of 256 equally likely
worlds at .05, versus zero under all cuts or conditioning on the
linear counts. This example uses a simple count. It does not
estimate the false alarm rate of the fitted whale statistic.

**Post hoc.** Do periodic strings make the excluded offsets irrelevant?
In [support.py](support.py), for 88 of 146 free voices no other cut
gives the observed linear change vector. For such a voice, nonzero
shifts can reach a fraction (n−1)/n of the full probability law on
change vectors. For every other voice they can reach all of it.
Multiplying gives **0.00006515** for the joint vector. For the raw
offsets, multiplying (n−1)/n over all 146 gives 2.34 × 10⁻⁹.
Different vectors may give the same fitted score. These small masses
alone say nothing about the size or direction of the tail difference.

## Independent reconstruction

With the same working directory, arguments and thread setting, run

```sh
python3 -IB "$E/verification.py" "$@" --simulate
python3 -IB "$E/anchor_posthoc.py" "$@"
python3 -IB "$E/compare.py" "$@"
```

The [second program](verification.py) rebuilds the joins, rings, step
pairs and model without importing the parent loader or scoring code.
Its [output](verification.txt) matches all three observed scores and
the original 79 exceedances in 2,000 draws. For the primary test it
uses a different generator (Philox) and 39,999 new draws. Its 2,241
exceedances give .05605 (95% simulation interval .05379–.05833).
The two estimates differ by about 2.25 combined simulation standard
errors. Both intervals are above .05. Neither run measures biological
uncertainty. The [additional anchor check](anchor_posthoc.py) and its
[output](anchor_posthoc.txt) are post hoc. “Last” uses the last eligible
voice in file order, regardless of when it last called.

[compare.py](compare.py) checks start order and passes the same rolls
to both programs after seeing the results. The mean scores agree to
within 1e−12 in [all 105 comparisons](compare.txt). This checks code
agreement independently of the Monte Carlo uncertainty above.

## Does the counterexample survive the fitted statistic?

**Post hoc**, using a [local plan](fitted-plan.md) written after the
simple example, before fitting the synthetic cases. Run
`python3 -IB "$E/fitted.py"` from the same directory. No data needed.
[This enumeration](fitted.py) calls the original #1752 logistic fit on
all 256 choices of the free starts in four artificial files. Each has
one fixed anchor. Even giving the anchors extra calls so that every fit
has full rank leaves the [same result](fitted.txt). The pattern with
all four 010 sequences has tail 1/81 excluding zero, 1/16 with all cuts,
and 1 after conditioning on counts. The first comparison rejects 16
of 256 equally likely cases at .05. The others reject none. This proves
a failure is possible for the fitted statistic on this layout. It does
not estimate an error rate for the recordings.
