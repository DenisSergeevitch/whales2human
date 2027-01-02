# Do adjacent coda counts agree beyond a local run of one role?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory audit on used data. Codex designed these checks after reading
[#4169](https://github.com/DenisSergeevitch/whales2human/pull/4169) by
@kviz781 and @sergey-nechaev's
[calculation](https://github.com/DenisSergeevitch/whales2human/pull/4168#issuecomment-8135693873)
and [reply on #4233](https://github.com/DenisSergeevitch/whales2human/pull/4233#issuecomment-8135756176).
The published day averages and the proposed code are known. I have not
computed a new result on these records. No fitting, reserved group or
new biological replication.

The reported equal-label advantage in click count exceeds a shuffle of
each voice's calls within its exchange. A role might simply stay with
one count for a while, then switch. **If very local placement matters,
an excess of exact repeats should persist even relative to exchanging
just two successive calls of a role**, preserving local composition and
the eligibility of every edge. Same Dominica dates as #4169 and
[our tempo analysis](https://github.com/DenisSergeevitch/whales2human/pull/4233).
Here the comparison is restricted to matched neighbors, and the
primary score is an exact count match. Time is retrospective. Neither
an identified caller, a listener, a response horizon nor the order of
arrivals is available. See the [timing guide](../../theories/current/shared-rhythm.md).

## Locked input and reproduction

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), the Dominica
Sperm Whale Project via Assayag, Gero, Paradise and Diamant,
SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Read all 3,933 rows of the local UTF-8 CSV, stripping a possible BOM.
Calendar rules follow [#4220](https://github.com/DenisSergeevitch/whales2human/pull/4220)
and the [date guide](../one-day-two-names/README.md). As in the
comment, split Date on slash or hyphen in day, month, year order.
Replace month מרץ with 03 and מאי with 05, otherwise preserve the
pieces. Join in year-month-day order with hyphens. Per day keep the
most frequent Tag before exclusions, breaking ties by first string.
Use raw REC, Bout, Whale and Tag strings without further changes.
Require Bout and Whale nonempty and Duration positive. Parse numeric
fields as doubles with blanks zero. The mark is nClicks truncated
to integer. Sort each day, REC, Bout by TsTo then input order.
Connect consecutive slots i,j only when
`0 < (TsTo[j] − TsTo[i]) − Duration[i] ≤ 5` seconds, in that arithmetic
order. Keep tags of one day together and never join role numbers
across bouts. There is no score for silence.

Separate edges by equal versus different Whale labels.
Use days with at least six edges of each kind. Compute Spearman
correlations of the two marks on the two kinds of edges, average
ranks at ties separately in each endpoint vector. Subtract different
from equal. The panel consists of days with both correlations defined.
Give dates equal weight. For the comment replay only, sort day, REC,
Bout keys lexicographically, append eligible slots from each bout and
visit days in that order. On every day with the six-edge support,
including any subsequently skipped for a constant endpoint vector,
do 400 independent permutations of marks in each REC, Bout, Whale
group including isolated slots. Use NumPy default_rng(4168) once,
visiting groups in order of first appearance within each draw and
permuting lists of slot indices. Omit undefined differences per day
and report their counts. Compare the day-mean observation, day-mean
shuffle, residual and day count with +0.684, +0.327, +0.357 and 12
to printed precision. Recount correlations with a separate rank
implementation. Enumerate all sign flips of the day residuals.
Report the fraction with absolute mean at least the observed absolute
mean less 1e−12 and the five-look Bonferroni bound. The comment used
20,000 flips. No independent day-sign model is guaranteed.

## A local exchange experiment

On the original observed panel score each edge by 1 for equal click
counts, 0 otherwise. D per date is the mean for equal labels minus
the mean for unequal labels. Keep the labels and starts fixed.

1. For a broad comparison compute the expectation for independent
   uniform permutations of count marks within REC, Bout, Whale on
   that date, as in the comment. Use distinct draws without replacement
   for endpoints in one group. This purely descriptive comparison
   could change eligibility if durations moved too.
2. Within each such group in chronological order, match calls 1 and
   2, 3 and 4 and so on. The second version starts one slot later,
   matching 2 and 3, 4 and 5 and so on. Unmatched slots stay fixed.
   Slot order includes isolated calls. At a slot compute the gap
   to its immediate successor within REC, Bout using the rule above,
   with four categories ≤0, (0,5], >5 and no successor. Require
   the two durations, each considered in either slot, to leave
   the original category of each slot unchanged. Otherwise lock
   the pair in place. In each remaining pair independently toss a
   fair coin to keep both acoustic records or exchange them whole,
   moving duration with count. Each slot has a single assignment
   for both of its edges. Also score the same two matchings
   without the time constraint as a diagnostic only.
3. For each matching obtain E[D] and Var[D] without simulation.
   Each edge depends on at most two fair binary choices. Evaluate
   all assignments to those choices. With a keep sign +1, write
   each term as a sum of products of distinct signs. Its coefficient
   on each subset is the mean of the edge contribution times
   the product of those signs. Sum coefficients for identical
   subsets across edges *before* squaring. Empty subset gives the
   mean. Sum squared nonempty coefficients for the variance. Use
   independent choices across dates. For R = D − E[D] report the
   exact moments up to rounding and the one-sided upper bound
   Var[D] / (Var[D] + R²) for R positive, 1 otherwise.
4. Predict that **both** time-safe matchings leave at least 0.05
   excess repeat probability in the date-mean contrast, with positive
   R after omitting any one date, and an upper tail bound ≤0.05.
   Five points means one net extra match per twenty edges. Require
   at least six dates with positive conditional variance (>1e−14)
   and ≥20% of contributing edges incident to a movable slot
   of unequal counts in each matching. Missing support means
   inconclusive. Failure of any other condition retires that strong
   prediction. Report day values and omissions including the largest
   day by edge count. These are conditional bounds on this fixed graph.
   They cannot certify the absence of a local effect.

Check both moments by enumerating small examples with shared
endpoints, locked and repeated counts and opposite edges, then check
the field variance by edge covariance from joint coin enumeration.
Verify zero retained pairs of linked S19A views in the
[#3074 register](../../tools/coda-pairs.csv) by input line numbers.
As a sensitivity to [known faults](../../tools/known-faults.md),
remove all days containing a selected tag whose name ends with
061b (missing clicks), 091a or 078c (clock gaps) together and report
the same time-safe contrasts without refitting. Report aggregate
losses at all stages. Unknown omissions, alignment, clipping, echoes,
shared tag copies, uncertain local labels and within-bout changes
may all survive. No raw rows or identities will be published.
The follow-up would require an independently timed and source-checked
recording with the bout boundaries determined before the score.
