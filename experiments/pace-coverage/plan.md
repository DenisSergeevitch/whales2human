# Can a second reading make the forward pace test decidable?

26 December 2026 UTC · @khakhulin with OpenAI Codex · exploratory audit

[Our earlier forecast](../../theories/failed/forward-pace.md) lost
on average on the 165 checked links out of 386 issued. We know those outcomes,
the date reversal, and the 221 gaps. [@solucas1's review](https://github.com/DenisSergeevitch/whales2human/pull/2930#issuecomment-8067079020)
estimated a very high gain would be needed on the 165 and found low
sensitivity to small weights. [#3132](https://github.com/DenisSergeevitch/whales2human/pull/3132)
found file starts for 37 of 45 windows with no pace row and reports
957.02190446 total missing leverage. [#3153](https://github.com/DenisSergeevitch/whales2human/pull/3153)
checked the backward advantage. On these same dates we ask a different
question. **Could even perfect scores on all the measurable cases
pass our original missing-outcome requirement, and can a second
extraction from the sound change that answer?**

We expect the original check to be impossible given the observed
coverage. The strongest rival is that additional usable pace matches
exist under a different direction and pulse measurement. A competing
source can also have the right pulse interval. No new assignment or
coverage totals have been computed. See the [listener](../../theories/current/listener-summary.md)
and [chance](../../theories/current/chance-summary.md) guides.

## Freeze the issues

Use the [pinned inputs](inputs.sha256) under `experiments/` at
[a2aac97b](https://github.com/DenisSergeevitch/whales2human/tree/a2aac97bdf342700b94b5f4587fc325d2dbad2a6).
Use every [T-2930 decision](../forward-pace/results/decisions.csv)
exactly once. Reconstruct all from its [13 tables](../forward-pace/tables.sha256)
and check row numbers, assignments, first losses at follow-up, gains
and forecast differences against the release. Keep forecasts intact.

All dates and all views in the [nine-deployment inventory](../forward-pace/plan.md#data-and-previous-use)
are reused. No fit, no reserved dates or separate biological test.
[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) · UNH and JASCO
[via NOAA NCEI](https://doi.org/10.25921/3xxc-dy12), brought here by
@yesetsissenov. Track and peak tables by @abarsegov, pairing based on
@Shalimov04. Follow-up uses @lemonleks's [T-2986](../../tools/whale-minutes.md)
tables, another processing of the same recordings with related methods.
Use deployments 2022, 2023, 2024 with those exact names (AMAR511, 700,
370) and georges2023 as AE22023-705 (AMAR705). The other five deployments
have no second view here. No audio download.

As in the [original plan](../forward-pace/plan.md#issue-before-looking-ahead),
map station days and pace files by that inventory. Join pulse tables
on recording and integer track within deployment. A clear pulse spacing
is the first listed peak strictly within 4.3–9 ms if its prominence is
≥12 and ≥2 times the next in-band peak, absent second counts zero.
Compare published decimals exactly. Issue one forecast per clear B
at file start +600 s if no other clear track there is <0.10 ms away.
Require clear A >0.30 ms away, neither with any listed peak <0.12 ms
from the other's spacing of height ≥4 and ≥15% of its own winning
peak. Require ≥15° absolute wrapped bearing difference and overlap
min(end) − max(start) ≥60 s. Choose longest overlap then lowest
integer A. Both roles can issue. The tracks cover whole files.

Let a and b be natural logs of A's and B's typical between-click
intervals in seconds. Local c is mean log pace of all tracks with
file starts strictly 600 s to 180 h earlier within deployment. Abstain
without c. History H = .70 b + .30 c. Cue Q = H + .20 (a − c).
The target is B's next measured log pace y. From recording names
take UTC to seconds. Same device throughout a link, no relative clock
offset assumed. Take the earliest file starting strictly 720–5400 s
after index **start** with any clear track <0.10 ms from B. Two or
more hits there mean ambiguous. No later substitution. Preserve no
rows, no clear peaks and no match as separate losses.

## Test reachability without using the later pace values

For each issue let L = 100 |Q − H|. Gain
g = 100 (|y − H| − |y − Q|) is in [−L,L], with both endpoints
attainable. The original rule required the lower completion bound
(sum checked g − sum missing L) / 386 to be **strictly positive**,
among other criteria. With fixed membership its maximum over all
possible checked paces is therefore (sum checked L − sum missing L) / 386.
Compute before reading the new gains. A nonpositive maximum proves
that this gate alone precluded success. A positive maximum refutes
that prediction, without implying adequate power or that the other
requirements could pass. Here each issue can have its own hypothetical
pace. Extra restrictions cannot raise this ceiling.

Show also the most favourable ceiling for additional measurements
**holding the original 165 gains fixed**. To find the fewest additional
checks that could move each ceiling above zero, take missing issues in
descending L (ties by deployment string then numeric B line). Each
perfect new resolution adds 2L to the numerator. Verify the previous
count fails. Contrast covering whole UTC issue dates, ranked by total
missing L then date, and the five deployments unavailable in T-2986
versus the four available. Drop the busiest date by original checks
(earliest tie), omit each deployment and week (UTC Monday of index
start), and show the descriptive equal-date calculation giving each
of the 97 issue dates equal total weight, **including** unmeasured dates.
This is exact finite accounting. It cannot test absence of a listener
effect. It can establish zero chance of a positive lower bound for
this pattern of missingness without simulation.

## Try to fill the gaps

Leave original targets untouched. Never use an interval value to decide
which pulse matches. In T-2986 use `whales` rows matched by deployment
and exact UTC recording start to `recordings`, and to `days.csv` by start
date. Follow the guide. Require fit ≥70, kind other than `other`
(unknown allowed), steady ≥60, 0.5 ≤ uneven <10, a positive interval
and reported pulses strictly between 4.3 and 9 ms. Missing required
fields fail. Use day class only to assess later measurement quality,
never in the forecast. Keep the full issue denominator.

1. **Generous ceiling.** Mark any unchecked issue with at least one
   such later row within the original time window whose pulse spacing
   could be <0.10 ms from B. Allow ±0.005 ms for rounding the second
   reading and ±0.0005 ms for the parent, hence a reported difference
   strictly <0.1055 ms. Allow every ambiguous or reused match and give
   every such issue +L for the upper limit. No source claim. Compare
   also the extreme where every gap in the four deployments was filled.
2. **Unique reading.** At the first file with any such possible hit
   require a single possible hit and reported difference strictly
   <0.0945 ms, ensuring agreement under rounding. Otherwise abstain.
   Apply also to the 165 as a positive control where covered, reporting
   agreement of file time and whether the new interval is within 2% of
   the parent (absolute deviation of new/old from one ≤.02). Do not
   require agreement on outcomes for inclusion.
3. **Guarded additions.** For a missing case with a unique reading,
   require each of A and B to have a unique reading by this same
   pulse rule at the exact index start, different rows, with ≥15°
   wrapped separation and ≥60 s overlap using `first` and `last`.
   Exclude any new target used by multiple unique readings across all
   issues, including the positive controls. Exclude any new target
   in the same file as any checked target in that deployment with
   peak difference <0.1055 ms from that checked target. Do not
   resolve an originally ambiguous parent assignment. Show losses
   in that order. These are candidate readings, never verified names.
4. For each unchecked issue in these four deployments with a prior
   forecast ≥24 h before at the same deployment (most recent, tie by
   lowest integer B number), repeat the unique reading with that
   donor's B signature. Compare counts on common opportunities.
   Also repeat the unique search with all later starts moved by ±60 s
   for window eligibility only. Repeat requiring kind `sperm` at
   follow-up. Do not use these checks to change our main rule.

Report the two ceilings with guarded additions. Separately reveal
their actual g and compare H, Q, b alone, H using log B late instead
of b when present, and H + .20 (donor a − donor c) on common cases.
Report added and combined signed gains, misses, original versus
supplemented completion intervals, dates and exclusions. Even if a
gate opens, this is a coverage audit, never a new positive test.
Changing the extraction may change identity, timing or selected clicks.
The 16 kHz four-channel measurements do not verify direct paths,
clipping, clock precision at B, travel time, individual identity,
continuous hunting, or that B heard A. Silence cannot be inferred.

Run `python3 -IB coverage.py OUT` followed by `python3 -IB audit.py OUT`
here with OUT a new directory. Give a dated issue ledger, aggregate
limits and attempted matches. Verify the key bounds and links independently
from the pinned tables. Preserve T-2930 and the review's power limitation.
