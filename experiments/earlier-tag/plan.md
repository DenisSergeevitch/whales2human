# When a coda shifts toward one recorder, does its mechanical trace follow?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## A measured association, with no fitted clock

Two tags record a series of the same calls. If the middle call of
three reaches the right tag **earlier than predicted from the other
two**, does that tag also gain short-timescale acceleration energy
relative to the left? A local vibration at production or proximity
to a strong pulse might affect both. Joint activity, missed leading
clicks, propagation, selection, tag slip and clock jumps are rivals.
Even perfect agreement cannot establish who called. This is a
retrospective question about paired measurements after all three
calls. No forecast of a listener, role labels, inferred silence,
independent dates, hearing, response or progress claim.

[Delay histories](../../theories/current/lag-memory.md) and
[#3816](https://github.com/DenisSergeevitch/whales2human/pull/3816)
compare models for one hidden delay. [#3809](https://github.com/DenisSergeevitch/whales2human/pull/3809)
uses one tag's slow motion and two coda schedules. [#3857](https://github.com/DenisSergeevitch/whales2human/pull/3857)
checks synthetic pulses in a recorder comparison. Here we use
both local mechanical records for the **same linked calls** and
cancel unknown affine clocks and constant sensor gains without
aligning to a caller. See the [movement guide](../../theories/current/listener-summary.md).
The input layout, prior scores and coverage including the 461 links,
timing faults and one-tag impulse controls are known. No contrasts
or new exclusions counted. Exploratory.

## Cases

Use S19A retagging by Assayag et al. at aab40e2 from the Dominica
Sperm Whale Project (link only), Jacobs et al. S06 v2 (CC BY 4.0)
and the S19A rows of @lemonleks' [T-3074](../../tools/coda-pairs.md)
list. Same encounters, shared with S01. Verify SHA-256 of the
[manifest](../heard-call.sha256) 04588b69b4dbf1d97138bc87ae0659b9fa3cd0aaf76a6f2285dad32ffb6f58e3,
each used input against it, [links](../../tools/coda-pairs.csv)
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b,
and [wear limits](../behaviour-labels/deployments.csv) from T-1821
a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee.
Use LF, header 1. Limit to four linked dates with both S06 files,
29 April 2014 (119a/b), 19 March 2015 (078a/b/c), 31 March and
1 April 2015 (090a/b and 091a/b). No 133b in the manifest, no
100a/b link. Treat 090 and 091 as one group in a sensitivity.

Within each ordered catalogue tag pair (left = tag, right = other_tag)
drop any link with either endpoint used more than once in that pair
before filtering. Remove part marks (part not 0) and rows with
nClicks outside 3 to 41 or any missing, nonnumeric or <15 ms gap
among the first nClicks−1. Group by tag pair and by REC and Bout on
**both** sides. Sort each list by left TsTo then CSV line as decimal
seconds. For every sliding triple of consecutive surviving links
require strictly increasing starts on both tags with both spacings
on both tags between 1 and 15 seconds inclusive. Do not require
matching click counts, equal labels or specific durations. The unit
is one triple. Triples may overlap. Never carry a triple across a
group boundary. The same physical call may occur on three tags.

For each tag require the interval from 5 s before its first start
to 5 s after its last inside the S06 sensor record and inside
[on_whale_s+30, off_whale_s−30], endpoints included.
Reject support beginning before and ending at or after 16,346 s
on 078c or 6,432 s on 091a, as flagged in [S06](../../tools/s06.py).
Like T-3809 take sample 0 at file start and S19A on the local tag
clock. No added skips or interpolation over holes. Require finite
raw A and M values in all used windows. Take the Euclidean norms of
second differences on the three original axes. They are unchanged by
a constant sign correction or rigid rotation per file. They need not
be invariant to changing orientation or error in recorded time.

## Symmetric comparisons

At the first listed click for each of the three events, let L and R
be local left and right times respectively. Define

    u = (L2−L1)/(L3−L1)          v = (R2−R1)/(R3−R1)
    q = (u+v)/2                   Y = sign(u−v).

Y = +1 means earlier than expected on the right. For a pair of truly
independent positive affine changes of time scales the fractions,
direction and q should be unchanged. Show the proof. Compute signs
by exact integer or rational arithmetic. Do not require a large excursion.
For a readable size give the linear residual in ms on the right clock,
1000 (u−v)(R3−R1).

At a start s use all centers at samples nearest to s (round halves
up) plus offsets 0 through 8 inclusive, at 10 Hz. For A take E =
mean over the nine centers of squared norm of the second difference
(previous minus twice current plus next). Define H = log E. Require
positive E in every observed and control window for either sensor.
For H on each tag subtract its linear interpolation from the other
two values using q. Take X = right residual minus left residual.
The sign should agree with Y more often than not if relative local
impacts mark timing excursions. Recompute X shifting all starts
on both tags by −3 or +3 seconds. Repeat for M as a diagnostic of
shared movement. Shifts can hit other calls. Compare the same triples
throughout. No filtering on energy size. Score 1 for agreeing signs,
0 for disagreement and 1/2 for a zero sign, including |X| ≤ 10^−12.

## Tests that could defeat the idea

Average within date over all triples and then over dates equally,
report every date, omissions, both shifted scores, ties and the
average of shifts. Require at least three dates with at least five
triples each (only these dates enter averages), primary acceleration
agreement ≥60%, at least five percentage points over the average
shift, and both margins after each date omission. A tie at a
threshold passes. Otherwise the proposed association fails or has
insufficient coverage. Report 090/091 grouped equally within group
and all groups equally weighted. No individual-triple significance
test. A separate subset keeps only the first, fourth, seventh, etc.
triple start positions in each eligible ordered link list, before
the timing or sensor screens, to avoid sharing links within a pair.
Also drop all triples using links with an endpoint present in any
other pair on the three-tag date. These are sensitivities only.

First-click omissions could change both the acoustic lag and which
sensor samples are queried. For the **same** triples take the
second listed mark on both tags for all three calls and recompute
Y only. Keep X and q fixed at the first marks, abstain on nonpositive
spacing of second marks. Report sign changes, first and second scores
on shared support and the effect of restricting to triples with all
three calls equal in count across tags. As another diagnostic set
the second event's mechanical window at each tag's t1+q(t3−t1),
instead of its observed start, keeping Y and q. This reduces direct
dependence of local sample choice on the contrast being tested.
For all secondary comparisons average over every original scoring
date with any surviving cases and report its support.

Verify the signs, window scores, case lists and baseline comparison
with an independent implementation. Construct a positive control on
three calls from two known positions with marks on the closer
recorder accompanied by higher mechanical energy. Also construct
an observational rival with no change of source (a first mark
missing on one tag suffices if it shifts the energy window). Show
explicit times and energies. A failed empirical prediction on these
reused recordings cannot exclude an effect on verified direct arrivals.
No raw data, tag positions or source rows to be redistributed.
