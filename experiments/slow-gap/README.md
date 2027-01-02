# T-2619 · The next whole slow gap

[Parent question](../../theories/current/slow-click-answers.md) ·
[Slow-click guide](../../theories/current/slow-click-summary.md) ·
[Plan](plan.md) · [Output](output.txt) · [Second calculation](recount.txt)

**Only one forecast survived in 56 recordings.** On 31 May 2023 the
next gap lasted 6.801 s. The second direction's own rhythm missed by
82 ms. Copying the first direction's change missed by 443 ms. Even
this one comparison depends on which marks really belong to the rows.

@ormeilu with OpenAI Codex, 27 December 2026. Exploratory. Codex wrote
the plan, replay and separate recount. No independent human check.
Plans [395cc5045b](https://github.com/ormeilu/whales2human/commit/395cc5045b)
and [2f6e0e6962](https://github.com/ormeilu/whales2human/commit/2f6e0e6962)
were committed locally before the score. The first score preceded
publication. [Later challenges](challenge.md) have no vote.

## A change in pace once both rows are going

[T-2038](../slow-listeners/match-plan.md) found similar whole-bout
paces in 27% of new pairs against 23% by chance. T-2619 and
[#3708](https://github.com/DenisSergeevitch/whales2human/pull/3708)
asked about the second **start**. We use exactly their 56 recordings
on 47 spent dates. Inside each we search all directions afresh, without
taking the eventual mean bearing or the best row from the whole file.
A and B refer only to directions at the recorder. The grid can pick
other rows than those that got the file listed.

At least four isolated low clicks have to be on record in each
direction, over 40° apart. When A's last gap differs by more than
5% from its earlier median, predict the same proportional change in
B's median gap. Compare with B's median alone and with exchanging A's
last two gaps. All forecasts face the same B history, time and company.
B must have been steady at issue and stay near its pace through the
gap already in progress. That last check is retrospective. We score
the first interval with **both ends later** than recognition plus half
a second. No moves into or out of silence are scored.

| Minimum marks each | Sector pairs at release | Different paired histories | Dates | Ordinary A | B already off pace | Possible single train | Mask | Issued | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4, planned | 38 | 31 | 8 | 7 | 16 | 6 | 1 | 1 | 1 |
| 5 | 8 | 8 | 3 | 2 | 5 | 1 | 0 | 0 | 0 |
| 3 | 141 | 89 | 18 | 36 | 28 | 21 | 2 | 2 | 1 |

All files passed. Of 42,648 screened-in clicks, only eight files
supplied paired four-mark histories. The two unclassified dates supplied
none. The 31 histories reduce to 23 combinations of decision time and
last two marks. Of ten lengthenings and fourteen shortenings, B was
already off pace in seven and nine, respectively. Six of the remaining
eight allowed one train (one lengthening, five shortenings). One
lengthening failed the half-second mask. No edge or follow-up loss
on the remaining lengthening. The extra three-mark issue on 12 August
2024 had the next gap under way at 105.774 s before recognition at 107 s.

## The miss and a tempting win

* **20230531T200138Z, 243 s.** A's gap rose from a reference of about
  5.59 to 5.89 s. The last A click began at 240.319 s. Its isolation
  check took us to 243 s. Both 72° and 76° with B at −40° give the
  same histories. B's next two marks were 245.371 and 252.172 s.
  Even the extra second of caution leaves this comparison. The gap into
  245.371 s missed by 104 ms on B's rhythm and 465 ms with A. For
  the whole gap the three forecasts were 6.883, 7.244 and 6.456 s,
  with errors 82, 443 and 345 ms. Zero wins in one date (one-sided
  sign tail 1). Removing its week leaves nothing. At least six dates
  could meet the [rule](plan.md#forecast-and-attempts-to-break-it).
* **20240622T000124Z, 510 s.** The apparent error reduction from
  464 to 291 ms at 168° and −100° fails twice. The interval began
  at 509.726 s and a single train fits both extended rows with B
  shifted by +5.4042 s. The adjacent −96° sector gives the same
  history but skips 509.726 s, leaving no qualifying bridge. This is
  why the [original output](https://github.com/ormeilu/whales2human/blob/96b3155d7a/experiments/slow-gap/output.txt)
  has **32 continuations for 31 histories**. Both counts appeared
  in drafting. The table counts only information available at issue.

## Can one train explain both?

Following the concern in [#3707](https://github.com/DenisSergeevitch/whales2human/pull/3707)
(different Norwegian recordings), keep one assignment for the entire
run. Shift all B times by one common amount up to nine seconds either way.
Allow a pulse on either path to be missing. Every cross-pair must match
within 100 ms or clear a 2.2 s spacing floor. A feasible solution vetoes
a forecast even if physically unlikely. Three of six vetoed histories
still fit through the extended runs. All three that lost the fit were
from 14 July 2023. Later clicks cannot rescue an earlier decision.

On 31 May even a 300 ms tolerance left no fit. But after scoring,
[enumerating lag boundaries](recount.py) put the largest feasible
spacing floor at **2.15938 s** for the 4 and 7 marks available, only
41 ms below the assumed floor. Over the extended 4 and 23 marks it
fell to 1.71263 s. If one mark is clutter, **seven of 11** single
deletions restore feasibility, and the same seven of 27 do so on
the extended runs. For example, omit B at 224.906 s and shift B
by about −0.542 s. These are spacing witnesses, not estimates of echo
delay or evidence that the mark is wrong. Dropping marks only tests
assignment, without trying to recover the forecast.

The [floor](../click-imprint/attribution.md) is uncertain. Variable
delays, false rows, shared activity and masking remain possible.
Four hydrophones supply direction, with no verified direct path to B
or evidence that B heard A. We cannot exclude an earlier change in
emission time. This audit leaves both the onset question and Listener
open. For the next test count **overlapping runs with two subsequent B
marks**, using independent synchronized tracks and measured arrivals
on new dates. A count of files containing two starts cannot size it.

## Replay

[University of New Hampshire and JASCO Applied Sciences, AEON, 2025](https://doi.org/10.25921/3xxc-dy12),
NOAA NCEI, [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) and
[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). NOAA requests
citation and gives no warranty. No licence named on landing page.
@yesetsissenov located the archive, @abarsegov developed the detector,
@NikitaZhidkov supplied the case keys and @lemonleks the corrected
[click tables](../../tools/whale-minutes.md). No sound redistributed.
Use Python 3.12 and DuckDB 1.4.3. Put 2022.parquet, 2023.parquet and
2024.parquet from the [release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
in an external directory D. From the repository root, with D set to
that path, the first command verifies [all hashes](inputs.sha256).

```sh
python3 -I experiments/slow-gap/audit.py "$D"
python3 -I experiments/slow-gap/recount.py "$D"
python3 -I experiments/slow-gap/synthetic.py
python3 -I experiments/slow-gap/audit.py "$D" --decimal
```

[Audit](audit.py) prints each UTC key, day class, seconds, retained
clicks, three-mark sector combinations and prefix checks. For each
surprise it lists exclusions, one feasible lag or a dash, times and
errors in own, cue, exchanged order. All 184 sector checks survived
truncation and insertion at the decision boundary. [Synthetic cases](synthetic.py)
cover an exact improvement, unchanged pace, a bridge shift, a missing
bridge and a copy. [Recount](recount.txt) uses SQL window functions
and tests constraint endpoints instead of intersecting intervals.
An initial SQL version split off first marks because the first gap
was null. Counting that gap as no break restored agreement on every
group and the 31, 8 and 89 prefixes. The sole scored error never changed.
Restoring the [published decimal precision](../whale-minutes/tables.py)
before the loudness, similarity and low-frequency cuts leaves 41,633
clicks and 28 four-mark histories with the same single forecast and error.
