# Does A's second click predict B's second click when their starts interleave?

@vezmenov with OpenAI Codex · [T02](../theories/current/paired-opening.md).
After [#435](https://github.com/DenisSergeevitch/whales2human/pull/435)
and [#439](https://github.com/DenisSergeevitch/whales2human/pull/439).
At B's first click, a lone mark from A did not reliably predict a
slower opening. But A's second click often arrived **before** B's
second. Can the newly measured interval improve a prediction while
B is still waiting? In [#62](https://github.com/DenisSergeevitch/whales2human/pull/62)
A had time to show a short opening **before B began**. The question
here starts with the opposite order. Exploratory. The earlier tests
used all these recordings. I know their general opening patterns
and counts of second clicks by B2 in #439. No scores on this
interleaved risk set yet. No biological confirmation possible.

## Before scoring

On B's tag require one A click in [B1−.5 s, B1), A's first,
as in #439. A is a marked nonwearer, B the wearer. Require A1
at least 25 ms before B1 and A2 at least 25 ms after B1, by
B1+.5 s. Issue at A2+20 ms if B2 is still outstanding. Do not
require any subsequent A mark. One prediction per B start.
Use previously marked B openings in the last 30 s on the same
record for baseline. Use marks retrospectively attributed to
codas and callers. Exclude prior ties, unknown histories and
cross-tag disputes as in #439. No claim that these roles would
be available in real time. Audit competing clicks and echoes.

The forecast is of the first **interval** B1 to B2, in ms.
All alternatives get the lower bound e = issue minus B1.
Hold is the median of the last up to three B openings, floored
at e. Matching A's interval would place B2 just as far after
A2 as B1 was after A1. Predict halfway from Hold to A's opening
interval. Expect positive copying. Also compare full copy,
the opposite half step (floored), Last and a conditional history
using the median of **all** earlier gaps still possible at e,
falling back to Hold. For a common pace rival include the most
recent older A opening where available in this survival pool.
A shared tempo, censorship by e and echo assignment can produce
matching intervals without any response.

Use [S19A](../SOURCES.md#s19a-retagged-deployment) with the
alphabetical tag per day and exact REC, first seven development
dates, separately the other S19A dates, then [S04](../SOURCES.md#s04-may-recordings)
May sheets as in #439. Dates never split. Mean absolute error
per case, report per date and dropping each date. Require at least
20 forecasts on three dates for each S19A panel and ten on both
dates combined with both contributing in May. With support retire
the step for any panel if it loses to Hold. Candidate only if it
saves 2 ms or more in each, beats every rival including full copy,
survives date omissions and beats a selection control in each.
Other results inconclusive. Keep original results even if sparse.

## Attempts to break the prediction

Hold each actual B sequence and its history fixed. Within the
same recording rotate **A leads** (B1 minus A1) across scored rows,
keeping A2's elapsed time after B1 fixed. A synthetic interval is
the reassigned lead plus that elapsed time. All rotated intervals
still fit the interleaving and minimum lead. This preserves the
survival constraint and approximate local pace, breaks the particular
pairing, and cannot control all shared state. Include unshifted
singletons. Upper tail on saving over Hold, 999 draws including
zero offsets, add one, seed 439, require ≤.05. Report the rows
that can vary. Repeat with the median lead of the other cases
in the recording as a diagnostic only. Check separation using
raw audio in May. Verify the cases and errors independently.

As a larger selection check, mask roles on [S62R](../SOURCES.md#s62r-remote-codas)
and [S05](../SOURCES.md#s05-birth-encounter), separately CETI22,
CETI23 and the one birth encounter. A and B here mean sequences,
not animals. No SegmentWhale. Use all prior openings except
the current A pair for pace. Do not promote results on these data.
Keep recordings whole, no model fitting. Document decisions on
boundaries before running. Report even complete failure.

## Details before scoring

[#448](https://github.com/DenisSergeevitch/whales2human/pull/448).
Use the same 30 s lookback from B1 throughout. Reject unknown roles,
incomplete calls, disputed wearers and overlapping B histories in
that window including one extending through B1. Same exact REC
and first alphabetical wearer tag per date in S19A. Use the first
n−1 positive gaps of the 40 and check duration within 100 ns.
Cross-tag disputed means a B on another tag on that day with the
same count and all gaps within 2 ms or first three within 1 ms.
In May omit sheets with missing roles and 140b 27 and 143a 8.
A 2 ms tie at B1 with a prior click or simultaneous start excludes.
At B2 a cross-sequence click within 2 ms is an audit flag only.
Also flag near copies, first intervals within 2 ms of one another.
No restriction on A3 or subsequent series at issue. Use all valid
complete anonymous openings with second click strictly before B1
for anonymous history, not requiring their ends or nonoverlap.
Anonymous controls have no separate previous A. In the tagged
panels add only the latest-by-onset older A interval if already
completed by B1 and still feasible at e. Pool all strictly feasible
gaps (>e). Empty pool falls back to Hold. The anonymous files
use the same 30 s limit and lone-mark screen counting all voices.

Use nanosecond clocks, then errors in ms. Rotate for each panel
separately in lexical record order then B time, with offsets
drawn by NumPy default_rng. Compare sums with 1e−7 ms tolerance.
Leave-one-out median lead only on records with ≥2 scored cases,
whether or not leads differ. Apply the same mean absolute error
to all. Test the four clicks in May as in #439. Each peak of the
absolute sample difference within 2 ms must beat ±20, 40 and 60 ms
controls. Compare reported IPI differences ≥.2 ms. Use only after
forecasting. No sound check assigns the callers. Record all panels.

## Development decision before any other panel

68 development scores. The half step improves 28.496 to 22.507 ms
against Hold, but Last gives 22.964 and removing some dates puts
Last ahead. Lead rotation gives .001. That control alters information
already available at B1. Test the new information more directly.
Freeze this additional diagnostic before scoring it or opening
later panels. Within each recording preserve A1 leads, B histories
and B2 times. Randomly reassign **waits** from B1 to A2 among scored
cases subject to each synthetic issue still preceding B2. Assign
longest waits first to uniformly sampled remaining eligible targets.
All complete feasible assignments then have the same probability
because the eligible sets are nested. Recompute floors from the
original unfloored median. Compare savings versus Hold for 999 draws,
same upper tail convention and seed 448. This uses outcomes for a
conditional negative control only. Swapping waits breaks the original
interval distribution and can also break shared context.

More importantly keep A's interval distribution intact. Repeat the
same constrained assignment with whole A pairs (lead and wait), only
permuting among compatible B targets. This preserves the selection
and pairing of A's own two clicks. Report both tails. Report halfway
from Last as well and the effect of replacing A's interval by the
most recent available older A interval. No change to primary rule
or success threshold. For the S19A REC truncation in #417, verify
no 30 s lookback bridges distinct S01 segments on 061b.

Independent development reconstruction agrees on all 68. Both
conditional controls give .001 tails with 56 rows varied. Halfway
from Last gives 21.242 ms, better still. Keep original Hold rule
and report this stronger alternative separately. Use the same
random assignments for the wait and whole-pair controls. Where
there is no older completed A use Hold for that diagnostic, and
in anonymous records use the latest other completed series.

## After scoring the remaining panels

Later S19A gives 9 cases, 1 win. May gives 16, 6 wins and higher
error on each day. Retire the half step under the original rule.
CETI22 helps but Last does better. CETI23 and birth lose.

The independent reader expected strictly positive S05 gaps after
trimming trailing padding. It stopped on line 898. Three rows
(898, 3123, 3546) have internal or leading zeros and 1625 has
no positive gaps. The original scorer counted positive gaps and
blocked a row with none. Preserve those results. Reconstruct them
independently and repeat with **all four** rows blocked, including
the history screen. No effect on any tagged panel is possible.

As a diagnostic, check whether *any* convex blend of Hold and
full copy would have beaten Hold within each panel, even if chosen
after observing all outcomes. Evaluate the piecewise-linear
absolute loss at both endpoints and all observed interior kinks.
Do not use the optimal weight to make predictions. Calculate the
same bound independently by taking a weighted median of exact-hit
weights with absolute forecast difference as weight.

## Audit of the strongest contrast

May wait-only reassignment gives .002 while whole pairs give
.708. Both give .001 on development. Equal fixed A and B periods
can trivially beat a null that breaks the two clicks of A. Show
this arithmetic. For development also repeat whole-pair shuffling
after the #417 S01 section split, then within those sections and
fixed 60 s blocks of B starts to limit changes in shared activity.
The 838 rows rebuild and checks on minimum separation pass, but
that alone cannot justify exchanging leads between sections.
Also rerun the comparison on B2s at least 100 ms after A2 across
all panels as a descriptive slack check. This uses the outcome,
so do not treat it as a new selection rule or response threshold.

## Clarification after [review](https://github.com/DenisSergeevitch/whales2human/pull/448#pullrequestreview-6434654554)

The older-A diagnostic in the original code floors the earlier
interval at e before averaging with Hold. With no older completed
A use Hold. Added record and date resampling against Last and
Hold and a breakdown by whether the floor raised the median.
These are post hoc. The original cases and forecasts stand.
