# Can three clicks recover a name on a different recorder?

[T02](../theories/current/shared-rhythm.md) · @ildarshidullin-png · 2026-12-20 · exploratory

A prerequisite for [#158](https://github.com/DenisSergeevitch/whales2human/pull/158)
is identifying a caller when local numbers change. I expect the time
between pulses **inside** a click (IPI) to let us name a returning
animal using just another whale's recording. A stable but shared
spacing could also assign a stranger the wrong name.

[#71](https://github.com/DenisSergeevitch/whales2human/pull/71)
checked stability and two well separated signatures. Here we allow
every name in a library from other dates and require rejection of
absent names. I have seen earlier link counts, some pulse values,
role disagreements and other work on these recordings. No scores
of this classifier yet.

## Ground truth proxy independent of the classifier

Use [S19A](../SOURCES.md#s19a-retagged-deployment) with
[S58B](../SOURCES.md#s58b-spectral-labels) codamd.csv at the ledger
revisions. Reference labels need a focal row, IDN other than 0 or
9999, and the same nonempty name on the focal catalog row by coda
number. Use Focal, never the Name on another whale's row.

- Group all views of each date. For complete positive series of
  ≥4 clicks, match equal lengths on different tags that day with
  every **between-click** gap within 2 ms. Exclude both sides of
  double focal credits, including unnamed counterparts. Exclude
  a nonfocal row matching multiple focal rows, a focal row with
  multiple matches on the same receiving tag, or an unnamed source.
- In each directed tag pair estimate the onset offset by the median
  of the *other* unique named matches (at least three others).
  Require agreement within 1 s. Use one view per source series,
  first receiving tag alphabetically then row. Count hits after
  shifting offsets ±30 s. Recheck with ≤200 µs gap discrepancies
  and ≤50 ms residuals. Use no pulse or role agreement to link.
  Labels are proxy credits, potentially informed by IPI upstream.
- At the third click of the remote series, use only its first
  three pulse intervals. Validate using the full series afterward.
  Do not pass names, tag, role, time, length or rhythm to the
  classifier. The source tag supplies validation only. Also score
  on the source view to check recorder effects, never as extra cases.

## Library and blind rule

Hold out one entire [development date](README.md#which-recordings-count)
at a time (106, 114, 119 in 2014, 061, 078, 085, 090 in 2015).
Then freeze the scorer before the later replay (all remaining S19A
dates, including spent F04 dates). Use only the seven development
dates for that library. No setting choices on later data. Report
earlier-dates-only enrollment as a development sensitivity. The
later replay is exploratory and cannot be fresh confirmation.

Take the median of IPI1–3 in ms. All three must be positive,
finite and below 65535. Missing values abstain. For each name use
the median of training date medians of its eligible undisputed
focal series (complete positive gaps, ≥4 clicks). Require ≥5
valid series per name per contributing date. Apply these rules:

1. Predict the nearest name only if within .05 ms and all other
   templates are ≥.10 ms from the query. Otherwise say unknown.
   These distances adapt the [Gero et al.](../SOURCES.md#s82r-recording-identifiers)
   field tolerances to an unfiltered roster and medians.
2. Compare always abstaining and always taking the nearest available
   name (ties abstain). For every known caller remove its template
   and count false names on the same queries. Test a one-click
   version using IPI1 against the same three-click templates.
3. For each date print true name recovered / known queries, wrong
   names / absent queries, total names issued, precision and
   abstentions. Give dates equal weight within each rate. Report
   the mean of recall and correct rejection as balanced accuracy
   (always unknown = .5 when both strata exist). Delete each
   contributing date and each true caller in turn. As a secondary
   check, apply the rule to all eligible held-out focal recordings
   once each to see which individuals can be evaluated across dates.

## Decision and replay

Assess remote known and absent performance separately. Require
≥10 series spanning ≥2 individuals and ≥2 dates for each rate in
each set. At that support, recall below 50% or false names above
10% fails that part. Candidate only if both sets clear both floors,
beat both baselines in balanced accuracy, retain the thresholds
after single deletions and tighter matching, and misname ≤10% in
the removal challenge. Otherwise inconclusive. Keep descriptive
errors even when support fails. Do not equate any result with
untagged ground truth, a unique physical signature or hearing.

Run `python3 -I experiments/remote_voice.py "$D"` then add
`--later` for the separate historical replay, `--details` for
linked row numbers, labels, predictions and misses. Put both
CSVs in D outside the repo. Independently rebuild the key links,
templates and decisions.
