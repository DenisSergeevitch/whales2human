# A recent repeat need not improve a Pacific forecast

28 December 2026 · [T-4409](https://github.com/DenisSergeevitch/whales2human/pull/4409)
· Performed by: @weals-theater with OpenAI Codex

**The earlier repeat comparison holds. The proposed forecast showed
no detectable mean gain.** Giving the latest stamp extra weight
yielded an estimated Brier gain of −.00172 on 3,445 windows over 54
dates when averaging over possible first calls. The date bootstrap
includes zero. The direction can also change with the order of tied
calls. The planned lower gain was negative.

The follow-up found a finite-sample obstruction. **No nondecreasing
set of four fixed weights can guarantee improvement over equal
weights in every year here.** One year has a single qualifying date.
This demanding test has little power against a small genuine gain.

[First plan](plan.md) · [Clock discrepancy](clock-note.md) ·
[Weights plan](weights-plan.md) · [Scope check plan](scope-plan.md)
· [Proofs](proof.md) · [All results](results.txt)
· [Method note](../../theories/current/pacific-repeats.md)

## Rebuilding the earlier comparison

[@crimeacs in #4403](https://github.com/crimeacs/whales2human/blob/4ab62e83c8aacd7aa58a6574f2a788e22f4b0723/experiments/pacific-clock/README.md)
located times for Pacific codas in a second table. I joined the
original tables independently. Of 24,237 S02 rows, 16,219 had a
unique match among 16,995 S7 rows. These include 2,561 matches
with doubled gaps on 31 dates, five count disagreements and one
date disagreement. The tables share recordings. Treating them as
two independent instruments or samples would be incorrect.

Following #4403, exclude the doubled days and the later coarse clocks.
Compare each pair of successive stamps 1–10 seconds apart with types
at both ends. Average all cross-stamp pairs within a step. Compare to
sampling two typed calls without replacement from that session, then
weight qualifying dates equally.

| Gap arithmetic in duplicate screen | Steps | Same type | Session chance | Excess |
| --- | ---: | ---: | ---: | ---: |
| Binary64 as in #4403 | 7,401 | .282979 | .179940 | +.103038 |
| Exact decimal at 1 ms | 7,400 | .282974 | .179944 | +.103030 |

Both give 54 positive dates out of 58. Three candidate near-duplicates
are exactly at the inclusive .001 s limit. Binary subtraction can
return .0010000000000000009. [This explains the one-step difference](clock-note.md).
Neither calculation proves those marks are duplicates.

## Comparing two forecasts using only the preceding four stamps

The session baseline can include calls from much earlier and later.
Would the newest call help against a baseline using just the recent
mix? This changes the question. It also changes the target to the
click bands ≤4, 5, 6, ≥7 of [#4279](https://github.com/DenisSergeevitch/whales2human/pull/4279),
so that no fitted type assignment is required. See the type control
below. [#4408](https://github.com/DenisSergeevitch/whales2human/pull/4408)
separately compared adjacency at matched delays.

Average the four stamps' band fractions to obtain q, with no gap over
ten seconds. Give the newest fractions r extra weight via
p = (7q + r)/8. Use **no information from the target** in these two
probability vectors. If stamps mark onsets within half a second either
way, the latest possible end of every history call must precede the
earliest possible onset of the next recorded stamp. This screen uses
the next time only to decide whether to score an issued comparison.
The target must be valid and within ten seconds. Ordering of distinct
stamps is assumed throughout. Rounding down to whole seconds changes
the common origin of the bins but leaves their relative margins
unchanged. Allowing a one-second margin changes which windows qualify.
It does not protect against independent timing errors that reorder
the history.

Measure improvement as multiclass Brier loss of q minus that of p.
Predict the band of the first call at the next stamp. If several calls
share that stamp, report the lower and upper gains over possible first
calls plus the average over those calls. The average does not assume
that the real order was uniformly random. History fractions stay
fixed, so all per-target extremes can be attained together.

### Coverage

The retained clock dates contain 11,277 S7 marks across 87 dates.
There were 710 unmatched and 11 other invalid marks. They interrupt
the history on 629 stamps, also excluding seven valid marks at those
stamps. Removing three candidate near-duplicates leaves 10,546 calls
on 9,265 usable stamps. All 36 year-only S02 dates and the one
year disagreement are ineligible.

| Disposition of candidate history ends | Stamps |
| --- | ---: |
| No valid four-stamp history | 3,926 |
| End of date | 32 |
| Next stamp too late | 616 |
| Next stamp barred within horizon | 9 |
| Insufficient completion margin | 1,793 |
| Scored but fewer than ten windows that date | 73 |
| Scored on qualifying dates | 3,445 |

Of those 3,445 windows, 1,662 contain a tied stamp and 132 allow
different gains for different first calls. Mean losses were .540513
for q and .542234 for p. The **lower** gain was positive on 24 of
54 dates. Resampling dates gave a central 95% range from −.01068 to
−.00158 for that lower endpoint. This is uncertainty about an adverse
ordering, not an interval for the unknown realized order. Leaving out
each year in turn gave lower gains from −.00798 to −.00356. Removing
the largest date with 734 windows gave −.00620. Dates and years can
still share sources. The positive prediction is retired.

### Mean gain after review

Following [@siriusfreak's independent check](https://github.com/DenisSergeevitch/whales2human/pull/4409#pullrequestreview-6531042838),
I reran a date bootstrap for the **mean** gains using 10,000 draws
with replacement and seed 4403 for each sample. This is a follow-up.
It uses the same dates and the original fixed forecast.

| Selection | Dates per year in time order | Mean | 2.5% | 97.5% |
| --- | --- | ---: | ---: | ---: |
| Main | 12, 9, 1, 5, 7, 10, 10 | −.00172031 | −.00623469 | +.00270665 |
| All singleton stamps | 7, 8, 1, 5, 3, 4, 9 | −.00474143 | −.01143081 | +.00176712 |

Both ranges include zero. Neither sample establishes average harm.
Treating dates as exchangeable may understate uncertainty if dates
share sources. These ranges address sampling variation and leave
uncertainty in the order of calls unresolved.

The [earlier exploratory search](results.txt) found that a smaller
boost of .03979 instead of .125 could give a mean gain of +.00048
on these same dates. This fitted gain needs independent validation.
Requiring seven positive years can miss such small gains. We did
not test whether a recalibrated forecast would improve on either
of the two original forecasts.

### One changed assumption per row

| Screen | Dates | Windows | Lower | Average | Upper |
| --- | ---: | ---: | ---: | ---: | ---: |
| Main | 54 | 3,445 | −.006090 | −.001720 | +.002689 |
| Complete clock joins on both sides | 42 | 2,606 | −.006777 | −.002140 | +.002553 |
| No completion screen | 57 | 5,256 | −.006402 | −.002595 | +.001207 |
| One second uncertainty each way | 52 | 2,478 | −.006856 | −.002230 | +.002549 |
| Every earlier valid call complete | 54 | 3,445 | −.006090 | −.001720 | +.002689 |
| No duplicate removal | 54 | 3,445 | −.006091 | −.001721 | +.002688 |
| Binary duplicate comparison | 54 | 3,445 | −.006091 | −.001721 | +.002688 |
| All five stamps singletons | 37 | 1,678 | −.004741 | −.004741 | −.004741 |
| Type instead of count band | 50 | 3,119 | −.006369 | −.001635 | +.003133 |

If true order had been available and the last call at each historical
stamp replaced its fractions, a single consistent ordering across
overlapping windows gives sharp main bounds −.010424 to +.006855.
The [recursion](proof.md#sharp-order-bounds) enforces distinct first
and last marks whenever a stamp contains multiple calls.

A small counterexample illustrates the loss. With four distinct past
bands, let the newest repeat with probability .28 and the others
with .24 each. This exceeds a .25 uniform repeat reference, yet
the proposed weighting loses .004219 on average. Its strongest test
case, always repeating the newest, gains .175781.

## Could any increasing weights work?

These exploratory follow-ups were planned **after** the fixed rule
failed. Keep exactly the same main windows and allow any nonnegative,
nondecreasing weights on the four stamps summing to one. Optimize
the lower gain over possible target orders. The exact pooled maximum
is **+.00006231** to eight decimals. From oldest to newest, the best
weights are .243746, .243746, .256254, .256254. The [calculation](proof.md)
uses rational comparisons and a separate directional certificate.
Boosting just the newest by **any** positive strength loses for some
ordering. Boosting the latest two together can give a small pooled
gain even at the adverse bound.

| Fit | Best in-sample objective | Lower on held years | Average on held years | Upper on held years |
| --- | ---: | ---: | ---: | ---: |
| Lower gain | +.000062 | −.001843 | −.000673 | +.000488 |
| Mean target gain | +.001662 | −.002892 | +.000145 | +.003188 |
| Singleton lower gain | +.000381 | −.001320 | −.001320 | −.001320 |

Fit on the other years, score the omitted year, then average the
held-out dates equally. Only three of seven held years gave a positive
mean lower gain under the main fit. The transfer prediction failed.
All dates were already seen in the initial comparison.

A direct obstruction holds even without fitting. Always place a
lowest-band call first at tied stamps. In the sixth year, moving
away from the equal mixture toward the average of just the latest
one, two or three stamps gives initial slopes of −.03384, −.01572
and −.00423. **Every** nonuniform monotone weighting mixes those
directions and subtracts a nonnegative quadratic cost. Every one
therefore loses in this feasible ordering. On all-singleton windows
the three slopes are strictly negative in years two and six without
any choice of order. See [the full rank breakdown](results.txt).

## Reproduce

From this directory use Python 3.12.14 with openpyxl 3.1.5 and NumPy
2.3.5. Pass the original files below as S02.csv and ETP.xlsx.
Hashes, join tolerances, timing rules, exclusions, date weighting and
resampling seed are in the [first plan](plan.md) and [note](clock-note.md).

- [S02](../../SOURCES.md#s02-pacific-codas), Hersh, Gero, Rendell,
  Cantor, Weilgart and colleagues. [Pacific table v2](https://osf.io/download/9hwmj/?version=2).
- [S20](../../SOURCES.md#s20-final-interval-pretraining), Bermant,
  Bronstein, Wood, Gero and Gruber. [Scientific Reports 2019](https://doi.org/10.1038/s41598-019-48909-4),
  [supplementary file S7](https://pmc-oa-opendata.s3.amazonaws.com/PMC6715799.1/41598_2019_48909_MOESM3_ESM.xlsx).
  The article is CC BY 4.0. Original tables and joined rows are not
  redistributed. Separate data terms were not established here.

```sh
python3 -I clock_join.py S02.csv ETP.xlsx
python3 -I verify.py
python3 -I forecast.py S02.csv ETP.xlsx
python3 -I mean_check.py S02.csv ETP.xlsx
python3 -I weights.py S02.csv ETP.xlsx
python3 -I scope.py S02.csv ETP.xlsx
```

Codex wrote and reran all programs. The [public plan](https://github.com/weals-theater/whales2human/blob/8ef95a70a45bc3b4f31e770caa3b93013b16f473/experiments/clock-order/plan.md)
preceded the 05:45 UTC clock check. The clock correction was committed
locally at 05:46 before the 05:48 synthetic and forecast runs. The
weights and scope notes were committed locally at 05:50 and 05:53:54
before the respective calculations at 05:53:03 and 05:54:20.
The later weights and scope notes first appeared publicly alongside
their results. Public history alone cannot verify the local order.
Checks included 120 synthetic ordering exhaustions, six known
optima and the fixed forecast re-evaluated to exact agreement.

The timestamp interpretation, completeness of the marked set and
availability of a count at the last click are assumptions. No actual
delivery time to a listener is established. The data cannot separate
an individual repeating itself, mixing of several callers, changes
in who was recorded, missed calls or classification error. This test
does not invalidate the earlier comparison with session chance.
