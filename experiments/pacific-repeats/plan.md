# Clock order and a forecast before the next start

Performed by: @weals-theater with OpenAI Codex

28 December 2026. **Exploratory.** [#4403 by @crimeacs](https://github.com/crimeacs/whales2human/blob/4ab62e83c8aacd7aa58a6574f2a788e22f4b0723/experiments/pacific-clock/README.md)
shares Pacific recordings with [#4279](https://github.com/DenisSergeevitch/whales2human/pull/4279).
Even its known +10.3 point next-type excess over session chance might
be local composition alone. A **lower loss after weighting the newest
stamp more than the other three**, with a completed history and ties
kept, would separate this fixed forecast from that explanation at the
four-stamp scale. It cannot exclude shorter changes in the mix of
sources. Compare [T-1530](../../theories/failed/call-memory.md).

Known before scoring: both reports, the join and step rules in #4403,
prior catalogue-order tests, source documentation, hashes and headers.
No new split, caller or recipient. One clock attached to shared marks
in two tables does not give two independent recordings. Test only the
next **recorded** count band. No evidence here of a listener, arrival,
a continuous recording or even that the stamp denotes a precise onset.

## Rebuild and check the clock

Use [Hersh et al., S02 v2](https://osf.io/download/9hwmj/?version=2)
(SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`)
and [Bermant et al. 2019, S20 supplement S7](https://pmc-oa-opendata.s3.amazonaws.com/PMC6715799.1/41598_2019_48909_MOESM3_ESM.xlsx)
(`c60e9712dd09a44ac912d4591f672cabc3ffea0241392fcb053ae20cfc16114e`).
Retrieve locally. Audit these rules from #4403 with a separate program.

- Match CodaNum to the integer represented by the trimmed text
  coda_number. Count prefixed records separately, never strip a prefix.
  For the first eleven intervals in seconds (blank zero), require max
  absolute difference ≤.0015. Failing that, mark as doubled if all
  differences from twice S02 are ≤.0055. Require unique accepted matches
  on both sides. Read FullDateTime as month/day/year plus 24-hour time
  for strings, otherwise spreadsheet datetime. Check whole seconds.
- Replay #4403 on accepted matches before the extra barriers below.
  Remove every S7 day with a doubled match, years ≥2013 and individual
  S7/S02 date disagreements. Sort by second then S02 input order.
  Discard a call of ≥4 clicks within two seconds of any of the last 30
  retained that day with equal count and all 30 S02 intervals within
  .001 s. Sessions split at gaps over 300 s or date changes.
- For each consecutive pair of distinct stamps 1–10 s apart with at
  least one typed call at each, compare all cross-stamp pairs of typed
  calls, weight one in total. Blank and #N/A are untyped. An empty
  stamp breaks the pair. Compare exact type agreement with two typed
  draws without replacement in the same session. Average within dates
  with ≥20 comparisons, then equally over dates. Check 16,219 matches,
  7,401 steps on 58 dates and .283 vs .180 to three decimals. Resolve
  discrepancies before the new score.

## One fixed contrast

For the forecast retain the same date exclusions. Count **every**
unmatched S7 mark and every bad match as a barrier at its S7 stamp.
Bad includes disagreement of counts or dates, incomplete ISO S02 date,
S02 year field inconsistent with date, or an active S02 gap below
.015 s. Use all valid counts even without types. Thin valid marks as
above. Any barrier invalidates its whole stamp and breaks history.
No bridge over a missing S7 mark is intended. A missing clock for an
S02 call remains possible. Show a separate check on dates where all
S02 calls have agreed S7 dates and no unmatched S7 mark occurs.

At each valid stamp with four successive valid stamps ending there
and all three spacings ≤10 s, take empirical fractions over all calls
at each stamp in the fixed bands ≤4, 5, 6, ≥7 clicks from #4279.
Use their average q. Compare p = (7q + r)/8, r the newest stamp's
fractions. Both use the same local counts. No fitting. Reveal no
future gap, availability or count to either rule. For scoring both
require a further immediately adjacent valid stamp on this date
within 10 s. Count missing, too late and barred separately.

Model stamps as onsets with error at most half a second either way.
Suppose counts become available at the last click. Issue at the latest
over all calls on the four stamps of stamp + .5 s + duration, summing
the first count minus one S02 gaps for duration. Score only if this
is strictly before target stamp minus .5 s. This retrospective screen
does not certify timing. Show separately no completion screen, a full
second each way, no thinning, single calls at all five stamps and
using S02 types instead of bands with untyped calls as barriers.
Each control changes one rule. Types may have been fitted later.

Score the sum over bands of squared error for q minus that for p
against the **first** call on the target stamp. Its order is unknown.
Report the mean over target calls and the sharp minimum and maximum
over possible first calls. All histories here use fractions, so one
choice per target is consistent across the date. Additionally ask
how results could change if true order had been available. Replace
each history fraction by the last call at that stamp. Bound this
score jointly over all within-stamp orders using each call once,
enforcing that first and last are different marks for a tie, even
if their bands coincide. Check the algorithm against tiny exhaustions.

Use dates with ≥10 scored windows per analysis. Average within date,
then over dates. Predict positive gain **even at the lower bound for
the issued fractional forecast**, with at least 10 dates, positive
after dropping each year and positive lower 2.5th percentile over
10,000 resamples of whole dates with replacement (chronological
vector, NumPy default_rng seed 4403). Otherwise retire that prediction.
Show sign counts and largest-date removal. Years and dates can still
share sources. Controls and ordered bounds describe sensitivity only.

Before field scoring check four synthetic bands. For a history of
four distinct bands, compare a uniform target, a target drawn from p,
and always repeating the newest. Check reversal by rewarding the
oldest. Also show why chasing the newest can lose even with more
repeats than session chance. No claim to identify alternation, missed
calls or recording errors from these data alone.
