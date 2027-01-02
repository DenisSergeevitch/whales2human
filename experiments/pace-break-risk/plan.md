# Does the size of a neighbour's change warn of a large change on B?

29 Dec 2026 UTC · @Arseniy3221 with OpenAI Codex · local exploratory.
Closest are [#1624](../norway-beat-plan.md), [#4541](https://github.com/DenisSergeevitch/whales2human/pull/4541)
and [#4753](https://github.com/DenisSergeevitch/whales2human/pull/4753)
on the same six S09 encounters. They predict signed changes. Even if
speedups and slowdowns cancel, a sudden change on A might predict a
large change in either direction on B beyond B's own recent instability.
Repeated B outcomes in a crowded scene could also create apparent skill.
Use one prediction per target and compare against breaking the timing.
Known published scores and sample rows. No reserved or independent dates.

## Fixed table and meaning

Use the 4,774 rows of [pace-rows.csv](../norway-beat/pace-rows.csv)
at 4eeaf01ec6, SHA256
7bffbe46057e224145a7300aa1777419e76fe76b92bcf8f8eb1295f9471aab81.
[WhaleSonic S09](../../SOURCES.md#s09-whalesonic), Rychen et al.,
ETH Zurich 2026, DOI 10.3929/ethz-b-000722140, CC BY 4.0.
Use @svetamorag's derived Rec-B tracks as released, no new detector.
Start dates 1, 19, 24, 29 December 2023 and 1, 11 January 2024 UTC,
each with any continuation, no other views. Assume overlap with #1064.
Do not pool local track numbers across recordings. This is outside
the original dialogue register. Read all rows, reject duplicate
(date, bin t, B, A) and disagreeing B fields within each (date,t,B).

As in [the export](../norway_beat.py), each bin is 10 s from file
start. Pace is log median interval with at least five regular intervals
starting in a bin. Previous, current and following B and previous and
current A must exist. Changes must be within ±.3, including the B outcome.
The two directions differ by at least five samples averaged over the two
input bins. Inherit the echo removal and whole-track selection. A regular
interval is within 25% (strict) of the median over up to five intervals
either side plus itself, with median strictly between .3 and 2 s.
That check can use later clicks. Even a completed nominal input bin
does not guarantee an available measurement. Distinct Kalman tracks
may swap, split, reflect one caller or share a foraging state. Neither
propagation to B nor identity is known. Conditional table test only.

## Fixed forecast

At the nominal end of t predict whether abs(db_next) >= .10, roughly
a ten percent break in pace. Use the maximum abs(da_prev) over A as
the only added cue. Include B log pace, previous signed change, its
absolute value, number of A and mean A log pace in the control. Also
report B alone (first three). Fit OLS with intercept, one row per B
decision, training on all other dates, no test centering, clip probability
to [0,1]. Report Brier means, relative gain (control minus extended
over control), unweighted decisions, by date and pooled. Give largest
adverse change per date with local identifiers and scores. Show the signed
coefficient of the added feature. Report all six full delete-date
refits (omit from train and test). No independent-click error bars.

Require >=500 decisions, >=4 dates with >=30 decisions and both
outcomes each, >=1% pooled relative improvement vs both controls,
positive added coefficient and gain vs the main control on >=4 dates,
positive pooled gain in every deletion. Otherwise fail the forecast
or call it underpowered if insufficient support. For a timing challenge
rotate the added feature alone within date and exact neighbour count,
sorted by (t, integer B), random nonzero circular offset per stratum
(singletons unchanged), 999 draws in lexicographic (date,count) order
per draw with Python random.Random(29122026). Refit. Require observed
gain strictly above at least 950 draws. This control preserves crowding
and date, not serial dependence or exchangeability. Report tied draws.
Also require positive gain for the same B target a full bin later
(db_next at t+1 on the same B, any A, features from t), and report t+2.
Use only linked cases and refit separately, allowing natural loss
of coverage. Delaying helps diagnose window overlap, cannot certify a
real-time forecast. No biological conclusion even if all gates hold.

Run python3 -I experiments/pace-break-risk/score.py using NumPy from
the root. Independently recount unique targets and losses.
