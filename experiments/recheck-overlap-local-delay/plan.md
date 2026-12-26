# Do whole-coda delay differences persist inside Hawaiian overlaps?

@SeiOkami with OpenAI Codex · 25 December 2026 · exploratory HEAR audit

The [T-2924 screen](https://github.com/DenisSergeevitch/whales2human/pull/2924)
uses whole-coda median arrival delays to distinguish paths whose listed
spans overlap. If a difference holds throughout the measured overlap,
each row's interior delay support should be separated from the other's
by the same 1 ms used on the whole-coda medians. The rival is that flank
clicks determine the medians and that the measured supports approach or
cross in the shared interval. Delay means the arrival-time difference
on the original array baseline. A train is a detector label. Its
emitter and any possible listener are unidentified. This is a
retrospective check after the two trains end. There is no behavior
forecast or test of whether a call reached another whale.

## Closest evidence and exposure

T-2924 found 10 strict onsets with a maximum of two paths and one with
three, across its five development fields. Its published 19 July triple
(429–431, header is line one), and its highlighted pair (805–806) are
known. [T-2940](https://github.com/DenisSergeevitch/whales2human/pull/2940)
recovered 11 of 12 marks from that pair on other receiver baselines at
2–18 kHz and only 6 of 12 at 4–15 kHz. The present check uses per-click
delays from the original detector and includes all strict pairwise
edges of the 19 July field, including edges in a triple. An edge can
exist outside an onset's lexicographically preferred maximum clique.
[#3060](https://github.com/DenisSergeevitch/whales2human/pull/3060)
checks chronological interleaving. [#3119](https://github.com/DenisSergeevitch/whales2human/pull/3119)
tests delay interpolation between coda anchors.
[#2934](https://github.com/DenisSergeevitch/whales2human/pull/2934)
uses age-matched pulse-spacing references.
[#3109](https://github.com/DenisSergeevitch/whales2human/pull/3109),
[#3110](https://github.com/DenisSergeevitch/whales2human/pull/3110)
and [#3111](https://github.com/DenisSergeevitch/whales2human/pull/3111)
use simulations. The detector's original grouping already depends on
delay, so the current table comparison does not independently validate
a path. Per-click delay ranges and time-join outcomes for this audit
were not read before this plan.

## Opportunities

Use exactly the catalogue encounter key 2017-07-19, associated with
its single field ID in the encounter metadata. Do not append numbered
continuations or treat negative times as a new encounter. Exact times
are seconds from 2017-07-19 00:00 UTC on the detector clock. Parse
all printed time and delay values as exact decimals. Require likely
at least 0.50 and no double, echo, endfire, turning, loose or edge flag.
Each row must start in a NOAA sperm whale detection using intervals
[start,end). The secondary panel is the subset of the same candidate
pairs with no other NOAA species marked at either start. Species
annotations do not identify individual clicks.

Take each unique unordered pair of retained CSV lines whose printed
[start,end) intervals intersect and whole-row printed delays differ
by at least 1 ms. Reconstruct the printed marks from the start and
successive cumulative gaps, and verify the count. Exclude the pair
if any cross-row mark difference is within 2 ms inclusive of zero,
or if three one-to-one cross-row mark differences, in chronological
order, fit in a single signed lag band of closed width 2 ms. Test each
signed difference as the lower band endpoint and find matches in
order. These are the T-2924 vetoes and can exclude genuine rhythmic
matches. Printed spans fix eligibility before viewing the individual
delays. Report the number of printed-span pairs before and after
the median and veto filters.

## Coverage and mark links

Restrict the mark audit to T-1090's published click coverage on
leg intervals [2256,4080) and [5160,7020) seconds. Both trains' entire
printed spans, expanded by 0.000050 s at both ends, must be contained
in one leg and in the union of recorded intervals from minute rows
tagged 2017-07-19 whose file occurs in the released click table.
For every such file derive its start from the YYYYMMDD and HHMMSS
fields of its name, ignoring all suffix seconds, and verify this
equals the minute table's start. Join on the case-sensitive basename
without a trailing .flac. A minute covers [start,start+seconds);
an uncovered interval or missing file yields no score. Also require
candidate click timestamps to lie in their own named file's covered
interval within the same leg. Use all published click rows in such
files, with no screen on delay, level or frequency.

For the zero-based mark k, match its printed reconstructed time to
every eligible click-table timestamp within the inclusive radius
0.000050 * (1+k) + 0.0000005 seconds. The first term allows half a
last printed digit for the coda start plus each accumulated gap,
and the second allows rounding of the click-table timestamp. No
fitted anchor shift and no nearest-delay or loudest-click tie break.
Each mark must have exactly one candidate, each candidate must serve
at most one mark across the two trains, and the assigned times
within each train must be strictly increasing. Otherwise abstain.
Report missing links and ambiguous links separately, even if both
occur for a pair. Deterministic pair-status priority is no coverage,
missing link, ambiguous link or reuse/order conflict, insufficient
interior marks, then scorable. Missing click-table marks are missing
information.

For a fully linked pair, intersect the closed intervals from each
train's first through last linked click. Include a mark exactly on
an intersection boundary. A pair needs at least two linked marks in
this common interval on each row. Count qualifying marks on both
rows and use only those to compute each closed delay range. Report
the signed range gap max(min B minus max A, min A minus max B)
and compare it to the absolute difference between the printed
whole-coda delays, in milliseconds. A negative range gap indicates
overlap, and zero indicates touching. The rule retains a scorable
pair when its range gap is at least 1 ms. One scorable pair below
1 ms falsifies universal persistence for the measured subset. If
all scorable pairs pass, or the denominator is zero, report exactly
which pairs received support and which abstained. Do not extrapolate
to abstentions. A range comparison is conservative and does not
assert that different extrema occurred at the same instant.

Report each eligible pair by source line number and stage, including
all misses, and whether all three edges of the known triple qualify.
Use unique pairs as units, and group edges by connected components
sharing a catalogue line or an intersecting printed overlap interval.
Report component counts and all leave-one-component-out totals. There
is a single spent encounter and no independent encounter variance to
estimate. Unknown multipath, imperfect detection, recorder geometry
and the common detector limit assignment of emitters. Continuous
recording does not establish continuous detection or silence.

## Inputs and replay

Use the pinned Git blobs in base
8f90e2d502a94403471a2b97830e937c86f29dc1. Both implementations verify
the original byte SHA-256 values before parsing.

| Path under experiments/ | SHA-256 |
| --- | --- |
| hawaii-codas.csv | 04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0 |
| hawaii-codas-encounters.csv | 5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66 |
| hawaii-codas-noaa-times.csv | 5e3e488acaa83005b6c9070aa6532666286989fdee9e34003fa3a599cb10e8f7 |
| hawaii-codas-minutes.csv | f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8 |
| far-groups-clicks.csv | daa20e10f06c6e0fc18a4d2767b7992ccfe92fd93da5bd8c390f18fc8f444f39 |

From the repository root, run both independently with standard-library
Python 3.11 or newer.

```sh
python -I experiments/recheck-overlap-local-delay/score.py
python -I experiments/recheck-overlap-local-delay/check.py
```

The verifier will enumerate candidate pairs and copy matches directly,
and recompute time-window and delay decisions without importing the
scorer. Source is [S08](../../SOURCES.md#s08-hawaiian-array), NOAA
Pacific Islands Fisheries Science Center, HICEAS 2017, DCLDE 2022
(DOI 10.25921/e12p-gj65). Credit @yesetsissenov for the T-1539 catalogue
and @lemonleks for the T-1090 per-click table. Follow archive attribution
and distribution guidance, with no separate licence assumed. Publish
only audit summaries and source line locators. No raw audio, new
encounters, or independent biological validation.
