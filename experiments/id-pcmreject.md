# The intervening record rejects all 85 original answers

[Plan aa84bfbd6](id-pcmreject-plan.md) · [Coverage](id-pcmreject-support.csv) · [Calibration](id-pcmreject-calibration.csv) · [Decisions](id-pcmreject-decisions.csv) · [Results and omissions](id-pcmreject-summary.csv) · [Rank check](id-pcmreject-check.txt)

**Retire this veto.** It removes all 42 absent-name issues by
withdrawing all 85 original .80 answers, including 31 correct
adjusted links. Only two of 236 query maxima exceeded every
intervening maximum, both already refused before the veto.
No precision estimate is possible with zero answers.

The verifier trained before reference day A. For each intermediate
and test clip, compute the maximum raw logit against that same
anonymous A gallery. Keep a #2503 answer only when the query's
maximum strictly exceeds every intermediate maximum. The winner
uses #2503's historical offset. No query-day batch information enters
the decision. Raw maxima avoid calibrating centered scores on clips
used to estimate their own offset.

| Adjusted winners | Slots | .80 hits / wrong / withheld | Record hits / wrong / withheld | Absent issues before → after |
|---|---:|---:|---:|---:|
| All supported |236|31 / 54 / 151|0 / 0 / 236|42 → 0|
| Without February 1 references |132|2 / 3 / 127|0 / 0 / 132|0 → 0|
| Mixed components excluded |188|13 / 14 / 161|1 / 0 / 187|9 → 0|
| Both exclusions |124|4 / 2 / 118|1 / 0 / 123|0 → 0|

The sole retained response after mixed exclusion was clip 362
on March 2. Selecting the highest raw scores at equal output
within each fold gives exactly the same choices by construction.
The mixed screen needs retrospective labels.

## Coverage and failure mechanism

Of 36 possible date pairs, 21 support training and 15 also have
an intervening day. The 236 slots span 81 original query components.
Calibration uses 1–5 dates and 9–89 original components per fold.
These are disjoint from training, references and queries within
fold, with reuse across folds. Separate components need not be
independent encounters. Calibration can contain both matches and
absences. In 11/15 folds the record came from an absent label.
For every February 1 gallery fold it came from clip 200 on February 2,
label 5561, absent from February 1. This one record blocked all
80 earlier accepted slots on that gallery. The first 5130 return on
February 2 has no intervening date and no supported score. There
were 30 incorrect links into 5130 on other supported queries before
the veto, none after it.

## Separate offset and record days

Ten pairs have at least two intervening days. Using the last for
centered calibration and the others for offsets gives 132 slots.
Original .80 answers have 7 hits and 26 errors. The record leaves
two hits (314, 316) and one absent error (307), all on February 17
against February 1. The matched top three raw scores yield zero
hits and three errors but no absent issue. Without February 1 neither
method issues anything. Removing mixed components leaves only the
wrong 307 link under this centered veto. Neither check supports a
usable calibration. Independent absent and present encounters with
verified emitters would be needed to estimate rejection performance.

## Replay

S07 boat recordings joined to S01 catalogue labels, credit Paradise
et al., DSWP and Sharma et al. [Sources](../SOURCES.md). Python 3.11.6,
NumPy 2.4.6 and scikit-learn 1.7.2. Use #2221 [inputs at 72e6cb5dc](https://github.com/alitsvin/whales2human/blob/72e6cb5dc720b636fbfd242a615eecc3fb029f7b/experiments/id-runoffmask.md) and pcmpast
126905051 with #2141 edges, #2215 witnesses and #2218 shortlists
in inputs. Original adjusted scores reproduce to 1e-12. The second
script recomputes all ranks from exported calibration maxima.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_pcmreject.py ../inputs ../research-id-runoff/experiments experiments/id-pcmpast-decisions.csv
python3 -IB experiments/id_pcmreject_check.py | cmp - experiments/id-pcmreject-check.txt
git diff --exit-code -- 'experiments/id-pcmreject-*.csv'
```
