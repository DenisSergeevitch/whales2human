# Does an identified companion's opening rhythm predict a later day?

@vezmenov · exploratory · 2026-12-20

A companion's current repertoire might tell us where another whale's
own repertoire is heading. At the end of a recording date d I
predict that more quick openings by other identified whales sharing
a recording with B predict a higher quick fraction on **B's next
observed date**. The strongest rival is persistent individual style
within a unit, combined with shared activity, sampling and attribution.
There are no start times in this historical subset. Never infer
turn order, proximity or who heard whom from row order.

Unlike [#26](https://github.com/DenisSergeevitch/whales2human/pull/26)
predict later repertoire rather than immediate timing. Unlike
[#62](https://github.com/DenisSergeevitch/whales2human/pull/62),
use identity across days and an earlier period. Related to
[#27](https://github.com/DenisSergeevitch/whales2human/pull/27)
and [W04](../discoveries/fourth-click.md).

## Before scoring

Join [S01 DominicaCodas](../SOURCES.md#s01-dominica-dialogues)
to [Project CETI's allcodas recording IDs](https://github.com/Project-CETI/Database-for-ship-noise/blob/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/Results.xlsx)
from [Diamant et al.](https://doi.org/10.1016/j.ecoinf.2026.103881).
Workbook SHA-256 `eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29`.
Use keys 1–4930, 2005–2012 only. Check dates, counts, unit and
IDN. See [Gero, Whitehead and Rendell](https://doi.org/10.1098/rsos.150372)
for photo and acoustic attribution, including calf ambiguity.
Use only plain four-digit individual codes within a consistent unit.
Never split merged labels or repair questionable codes.

I inspected headers, some rows and prior W04 results, screened
recording, date, name and ID coverage, and counted possible later
observations before excluding disputed identities. 51 of 204 recording
names have at least two nonzero labels, including ambiguous ones.
No forecast scores or cross-day opening associations inspected.
The 180 ms definition comes from #62. Dates here have also been
studied for other questions. This is exploratory reuse.

## Prediction and comparison

- Use every valid positive first gap, quick if ≤180 ms. Count one
  forecast per (B, d). Each companion A is a distinct other identified
  member of B's unit sharing at least one exact REC with B that day.
  Use only A's calls in the shared recordings for the cue. Average
  companions equally. Pool all of B's calls that day for its own
  forecast. No requirement about B's future presence to issue.
  Score only at B's first later calendar date with valid calls,
  however distant. Absence of later data means unknown. Exclude
  identical full interval sequences within a date attributed to two
  individuals (≥3 gaps, rounded to microseconds). Count all guard
  losses. No launch tag dates.
- Define U = (1 + prior quick count)/(2 + prior count) over all
  identified whales in the same unit other than B strictly before d.
  Use .5 when empty. B's own history H uses the same formula
  on B only. B's current forecast P uses all B calls on d with
  four pseudo-observations at H. For each A shrink its own past
  strictly before d toward U with five pseudo-observations to
  obtain Q. Update Q with its shared recordings on d, giving Q
  weight five, to obtain R. No future observations in forecasts.
- Compare C = .75 P + .25 mean(Q) to F = .75 P + .25 mean(R).
  Also compare P, repeating B's raw fraction, and a shared situation
  control replacing each R with the corresponding update from
  unidentified IDN 0 calls in the same shared recordings. Use Q
  when this alternative is unavailable. Repeating a familiar
  individual's repertoire alone should not earn the current cue credit.
- Loss is squared error of the predicted **fraction** vs the later
  observed fraction, averaged over recipients within target date,
  then equally across dates. Also report per-call Brier averaged
  the same way. Development target dates through 2007. Later
  targets from 2008 onward use the identical rule. Calendar split
  chosen after inspecting the date inventory. Use expanding histories
  with no tuning. Earlier outcomes can become later histories. Flag
  transitions crossing the split. Report pooled counts, delays, date
  and identity deletions, unit breakdown and individual misses.
- Shift A's *recorded* quick indicators cyclically within A in
  chronological order across its available calls (tie by coda key),
  independently per whale, 999 draws, seed 81. Use only to break
  current cue alignment, holding all baseline histories, identities,
  targets and counts fixed. Shifts may use later calls. This is a
  diagnostic null, never a forecast. Report add-one upper tails.
  Separately exclude intervals over 30 days, require ≥3 B calls on
  both dates and remove approximate cross-ID duplicates on d and
  target (same length ≥4 clicks, all gaps within 2 ms). Recompute
  histories, opportunities and outcomes for that duplicate check.
- Require ≥12 scored forecasts, ≥8 target dates and ≥4 distinct B
  per set. Seek savings of ≥.002 over C in both sets, beating P,
  repetition and shared controls, positive after each target date
  and recipient deletion, positive on all three challenges where
  scorable, and tails ≤.05. Adequate support but nonpositive average
  gain over C on either set fails this rule. Other misses inconclusive.
  An apparent advantage cannot establish copying, communication or
  a particular animal's access to the cue.

Verify the core result independently. A closer test needs timestamps
and independently identified callers in new encounters. Keep both
source tables outside the checkout. Python and openpyxl, from root.

```sh
python3 -I experiments/later_repertoire.py "$D" --details
```

## Implementation before scores

For duplication compare all assigned calls that date across any
recordings. Remove both members of every matching pair. Apply the
same screen on each date independently to avoid looking forward.
All plain four-digit codes have just one unit in these data. Include
all IDN 0 calls in the exact shared recording on d for the ambient
control. Use Python Random, sorted individual codes and uniform
integer left shifts including zero. Count ties to within 1e-12.
Recipient deletions exclude that recipient's forecasts without
changing other recipients' histories.

## Additional diagnostics after both scores

The saving of .00417042 in development reversed to −.00390470 on
later target dates. No changes to the prediction. Several targets can
share one issue date. Delete each issue date's forecasts in turn as
a post hoc influence check. Report the full comparator scores within
30 days and for issues from 2008 onward as well. A separate workbook
recount already checked these subsets.
