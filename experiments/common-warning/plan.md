# W01 · Which Gulf reader gives more advance notice on the same calls?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory audit

[T-3250](../../discoveries/own-clicks.md) by @Tenischev reports 767/918 vs
733/1,226 right on live Gulf readings. It also scores the second reader
against the first reader's row. On those **same, spent** recordings,
a large first-reader lead in **one or two assigned clicks still to
come** when both warn and the endpoint is held common would separate
useful advance notice from different row selection, scoring on one's own
row and recognizing an ending already reached. [#5518](../../theories/failed/late-warning.md)
compared late gaps with pace-matched peers. [#5825](https://github.com/DenisSergeevitch/whales2human/pull/5825)
compares silence with a gap. This compares two clocks for the gap itself.
See the [ending guide](../../theories/current/ending-guide.md).

## Fixed before computing paired answers

Use the seven public derived exports in [own-clicks](../own-clicks/)
at `4bde9582d304ed41fab9e1171fd87b1887cb230a` (`live-1..3`,
`calls-1..2`, `others-1..2`, each .csv). Check their hashes. No audio,
practice, Pacific, model fitting, holdout or new observations. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
by BOEM, Cornell and WHOI via NOAA NCEI. Existing selections and
aggregate answers above and in [#4759](../w01-seed-deadline/README.md)
by @SeiOkami already seen. The audit concerns assigned click sequences
on a single recorder. No identified sender, recipient, reception,
biological silence or behavior. Missed arrivals, echoes and other
animals remain possible. No change to translation progress.

1. Start with every `sea=gulf` live row. Drop dep04_s9 from file date
   20200402 inclusive as in #4759. For cut (A) and second (B), reproduce
   their sure timely score when kind differs from lost, click and left
   are filled, after=0 and sure=1. Right means left ≤2. The saved
   W01 events are the first ≥100 ms gap ending at click nine or later
   on a rapid opening as selected in [live.py](../own-clicks/live.py).
   Use these flags directly, without redetecting or filtering by final length.
2. Keep both sure and timely on the **same** live row, kind counted.
   Join to calls by deployment, encounter, file, start and clicks, then
   others by file and start. Require unique links or report and abstain.
   For both triggers require end_ms minus since_ms >0.1 ms, applying
   #4759's firm handoff test symmetrically. Repeat allowing ties within
   0.1 ms on either side (both differences ≥−0.1 ms). A tie could be
   legitimate. Actual warning emission times were never logged.
3. Use **the same ending for both** within a row. Score separately on
   the retrospective place and second tracks from calls.gaps_ms and
   others.second_gaps_ms measured from calls.start, and on voice from
   others.voice_gaps_ms offset by 1000 × (voice_start − start) ms
   following [count.py](../own-clicks/count.py). Include the first click
   and sum printed gaps. These are three reconstructions, not independent
   witnesses. In particular a retrospective seed can differ from the live one.
4. For each trigger end_ms count reconstructed clicks strictly after
   end_ms + 21 ms (the sound allowance in live.py). Compare A minus B
   on the fraction with **one or two** remaining. Zero and ≥3 are both
   misses. Also tabulate zero and ≥3, the both / A only / B only / neither
   table, and the original ≤2 task at end_ms + 1.6 ms (parent matching
   tolerance). Count emitted triggers by their credited times only.
5. Bound sensitivity to the endpoint by summing the minimum and maximum
   paired difference over the three tracks **on each row** before dividing
   by paired count. These are exact extremes for these printed alternatives.
   Also widen for rounding. At click index i (zero-based), include ±0.05
   ms per summed gap, ±0.05 ms for end_ms and ±0.10 ms extra for the
   voice offset. Count certainly and possibly later clicks using the
   lower and upper difference respectively. Let either forecast take any
   integer remaining count in its interval on the common track before
   bounding the paired difference. This outer range can be conservative.
6. For deletions join all retained Gulf live rows connected by equal
   encounter or equal UTC file date, transitively. Report date and
   encounter support, each block, all single-block deletions including
   the largest (ties by earliest date), and witnesses to disagreements.
   No inference treating rows as independent. Use the ten-point target
   from #5518. An A lead of at least ten percentage points is robust only
   if the lower rounded bound reaches it overall and after each deletion
   on both handoff rules. Below target even at the primary upper bound
   defeats that lead on the strict panel. Otherwise leave it unresolved.
   Require at least two represented blocks per panel for a verdict.

Run `python3 -I experiments/common-warning/analysis.py` at the repository
root. Check synthetic ties and differences, then independently recount
the paired nominal scores from the locations of the last and third-last
clicks. Log discrepancies and departures. The uncertainty resolved is
how much reader preference is possible under these particular clocks,
labels and row restrictions. Unseen real endpoints could lie outside them.
