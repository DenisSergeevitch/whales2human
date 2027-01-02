# After choosing a finder threshold, does its gain travel to other files?

2 January 2027 UTC · Exploratory follow-up to
[@Tenischev’s #5722](https://github.com/DenisSergeevitch/whales2human/pull/5722).
Performed by: @weals-theater with OpenAI Codex.
Upstream `27f76feef04ff7e679d5665b2ddeef51d8503d30`.

The parent finder gains on hidden calls when its score limit is
set for ten finds per hour of hunting sound. On earlier real call
lists its average advantage over click-only is also positive in
both rounds, with wide intervals in the Pacific. This calibration
uses the whole set of hunting pieces, including recordings shared
by both rounds. Would the gain be available in **different files**
from the ones used to choose a threshold?

I predict the full finder (`both`) recovers a larger share than the
click-only finder (`first`) on each kind of call in both rounds, with
no more hunting finds per hour than click-only in either round.
One tie or loss on any of the four recovery differences, or a higher
hunting rate in either round, defeats that joint prediction. This
strict criterion distinguishes recovering more at the same or lower
cost from recovering more by accepting additional background finds.
It is a descriptive test of the selected cutoffs, with no biological
or population claim.

I saw the published pooled and sea-specific numbers, reviews,
scripts and headers and checked support from recording names,
durations, levels and call keys. The 82 repeated recordings leave
61 and 53 exclusive files, including 122 and 112 distinct earlier
calls. I have not computed split cutoffs or performance. I checked
the ledger, faults, [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and concurrent work including #5738 and #5750. Both rounds and every
recording are reused. Their selection, model training, comparison
method and score construction predate this plan.

## Fixed inputs

Use the [finder test records](https://github.com/Tenischev/whales2human/tree/0bf79e22f9ac33fbc46bcc8ac15960b778640278/experiments/coda-catalogue/finder-test)
at `0bf79e22f9ac33fbc46bcc8ac15960b778640278`. Stop on a SHA-256 mismatch.

| File | SHA-256 |
| --- | --- |
| pieces.csv | a75f130ea2ed69a1aa52f605a4ada568b666a3b614e418c336fe28cb36294b74 |
| finds.csv | b7f5b7593db78052f08254b02c635fb940536c4b579b88bcc839d377c579e366 |
| trials.csv | 4d76374effacab53130f3bc12150f9845ed89cf53a328a6888487cf2c8e8dae4 |

Sources via @Tenischev are [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
from NOAA and [S01](../../SOURCES.md#s01-dominica-dialogues) for
planted rhythms. Use only those three derived tables. No sound or
new finder run.

## Calculation

1. Use the parent's round-specific pooled rule and recording keys
   (`recorder`, `recording`). Restrict to pieces with `hunting=1`
   for calibration and background rates. Hours H are the sum of
   listed seconds divided by 3600. Overlaps count as separate
   exposures, as in the parent. For each method take the
   (floor(10H)+1)th largest find score and require **strictly**
   higher for a hit. Check that the cut is at least the minimum
   released find score in each contributing sea for that method
   and round. Otherwise unreleased scores could matter and that
   result is unresolved. Missing trial scores mean no hit.
2. First reproduce the pooled rounded recovery percentages at 10/h
   in first.txt, second.txt and once.txt. Hidden trials count from
   22 dB inclusive. Each earlier real call contributes once in
   its round, by averaging over trials with its `call` key.
   Stop on an unexplained discrepancy.
3. In each round calibrate on files appearing in both rounds. Apply
   those two thresholds unchanged to files appearing only in the
   current round. Score planted and earlier calls, hunting hours and
   finds in each round. Report paired differences, plus gains and
   losses on the same trials with reciprocal weights as above.
   Verify by a separate implementation.
4. Diagnostics only. Break down the same comparisons by sea with
   the same thresholds. Recalibrate on the exclusive files' hunting
   pieces at 10/h to compare recovery at similar realized burden,
   explicitly reusing test controls. For the primary rule omit
   each calibration recording once, recomputing both thresholds,
   then omit each exclusive recording once with thresholds unchanged.
   Give ranges of all differences and passing counts. Report any
   incomplete support separately. These checks reveal sensitivity
   to a single file. They do not create independent experiments.

The planted challenges are artificial and the earlier calls are a
selected list. Hunting pieces may contain unmarked calls. Recordings
can share dates, sites, background sound or animals. The split keeps
files separate for **calibration only**, with substantial dependence
still possible. It does not assess a new site or unseen population.
