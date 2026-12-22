# Do geographically widespread types return more often in other areas?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

We selected this question from a [50-question screen](https://github.com/weals-theater/whales2human/commit/fe888dd707a4eeca0e4e3319fcd95381affeb6ca).
The screen used the [Hersh et al. S02 v2](../SOURCES.md#s02-pacific-codas)
Pacific catalogue, SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
It tested repeat **registration** of a named coda type in the next
observed year of that clan. [#680](https://github.com/DenisSergeevitch/whales2human/pull/680)
and [#690](https://github.com/DenisSergeevitch/whales2human/pull/690)
compared opening shapes with earlier reference calls.

## Already seen

On valid dates, keep unique date, grpvar and coda_number keys with
a known clan and two positive initial gaps within the declared count.
A named type needs at least three calls in the starting clan-year.
Compare multiple loc codes against a single loc in the same clan,
year and count band (3–5, 6–10, 11–20, 21+). Use only strata with
both groups. The next year with eligible calls for that clan need
not be consecutive. Unknown types count toward sampling effort.

Among 908 type-year candidates, 23 complete strata gave a mean
difference of +20.47 percentage points with 2/9,999 permutations
as good. Capping the next sample at 20 gave +20.22 points. Exact
starting counts gave +22.54 points in 21 strata or +8.19 after the
cap. This plan is written after those scores. Preserve them.

## New test before its score

Repeated sampling can favor widespread types twice. They may have
more starting calls and dates, then have more chances to reappear
at one of their known locations. In each original stratum take
**all** broad versus single-location pairs whose larger count is
at most 1.5 times the smaller and whose numbers of distinct starting
dates differ by at most one. In the next observed clan-year remove
all calls in the union of the two types' starting locations. Require
at least 20 remaining calls. This does not exclude encounters with
the same animals or places visited in still earlier years.

Estimate the chance of seeing each type in the same uniformly drawn
20 calls without replacement, exactly. Give pairs equal weight
within starting clan-year and clan-years equal weight overall. Report
every filter count, individual losses, and a separate implementation.
Repeat without the location restriction on those same pairs, with
exact starting frequencies, and with exact starting date counts.
Show every single clan and starting-year omission. Bootstrap 10,000
times by whole starting year, retaining all clans. Repeated types,
areas and follow-up years still make this uncertainty conditional.

Require ≥20 pairs across ≥6 clan-years, ≥3 starting years and ≥2 clans.
With support retire a nonpositive difference. Advance only at ≥10
percentage points, a positive lower 95% limit, positive gain on every
year and clan omission and in both exact-match checks with at least
five pairs each. Otherwise leave open. No new data, independent
population, vocal sequence, caller identity or response is claimed.
