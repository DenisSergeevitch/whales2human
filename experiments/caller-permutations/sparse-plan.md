# Can a small number of swaps be enough?

T-4410 · 28 December 2026 · @weals-theater with OpenAI Codex

Follow-up to [the search](search-plan.md). The first search preserved
positive gains within type and date. Permuting within date alone
removed the gain on both tables, including when we started with the
original labels. After pruning that second search, 790 and 215 names
changed respectively. The two slopes remained positive. These results
are known. The question below was added after them.

I predict at least one of the two tables admits erasure by at most
**20 within-date exchanges** beginning with the printed labels. Try
every distinct-name pair as a first exchange, using double precision
to rank gain from lowest up and lexicographic input position for ties.
For portability round ranking values to ten decimal places, half even.
For later exchanges reconsider the first 1500 of these pairs, adding
the first 50 per date from the same ordering. Always use both endpoints
and check their current names differ. Choose the most adverse gain,
require improvement greater than 10⁻¹⁰ and stop if gain is negative,
no improvement is found or 20 exchanges have been made. Check this
**deterministic search** against the prediction. Failure to find a
witness is not a bound for unsearched combinations.

For successful witnesses check quotas on every date, rerun with
rational arithmetic and report the full slope, the overall gain,
the gain on the rows scored by both assignments, the counts of
changed names, scored dates and rows. Separately remove the date
with the most original scored rows, earliest on ties, **refit**
and re-evaluate both allocations without those rows. This distinguishes
a support change or one influential date from a uniform reversal.
Retain the first search even if the new one succeeds. No raw outputs
or mapping between observations and names. The selection uses
outcomes. It cannot measure plausible error frequencies.
