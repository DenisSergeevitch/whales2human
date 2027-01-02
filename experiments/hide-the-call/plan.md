# Can a reader find the Gulf call clock from activity ending a minute earlier?

2 January 2027 · @weals-theater with OpenAI Codex · exploratory T-4386 audit

[@Tenischev's #4386](../../discoveries/down-after-a-call.md) found +.115
in net sinking after the selected call versus nearby clocks in 73 Gulf
encounters. Quiet and ascent before a coda could make that clock unusual
even if the coda had no effect. [#4387](../../theories/failed/gulf-phase.md)
predicted the *outcome*. [#5851](https://github.com/DenisSergeevitch/whales2human/pull/5851)
balanced two features within encounters and [#5746](https://github.com/DenisSergeevitch/whales2human/pull/5746)
matched across dates. I have read those results, the parent phase audit
and both panels' descriptions. Here the model learns **which clock was
selected**, without seeing the subsequent outcome. Does placing zeros
by that rule in other encounters recover at least half the net contrast?
See [the listener guide](../../theories/current/listener-summary.md).

This checks a reference distribution on spent panels. No new holdout,
individual source or listener, causal forecast, detection of silence or
progress claim. The selected call is the cleanest of an encounter in
retrospect. Comparisons may contain other codas. Fits are retrospective
and the tables provide no bound on filter or detection latency. Even a
successful model may pick up how analysts and instruments select calls.
No inference about a missing animal response.

## Inventory and split
Use [group-turns](../group-turns/) at
`7c3fa798c083ac31a72abbe86505265e0ee5d7d3`. Read the three listed
files in each directory. SHA-256 in order encounters, moments, pieces.

- [new](../group-turns/new/encounters.csv), 73 encounters, primary.
  `2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58`
  `7936b0d5ec379a57d831cf4c295647fc46398c40090a7197c6ff2a9c443c37b0`
  `58ae787b6736edf40048f7d3f011691d8a642bb85c3b864dbf6bc635530810fa`
- [known](../group-turns/known/encounters.csv), 87, training only.
  `f83497f2de8ebe8ef2c362d2660df09523bc133599b03c1ab36539629584cbed`
  `f4b3806c159a96df591a77e53f27b032fd5aaebfd4649815b17c991d5d0ef7de`
  `372b7e8d91c32ec4e98d681df778a3c17b52fed0e1d1f1b623d0cdf7a2277285`

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell and WHOI via NOAA NCEI. Use only these derived exports. Bind
all rows across both panels transitively by any UTC day intersecting the
selected clock ±2 hours (recorded span −68 to +72 minutes). Exclude
any training group touching a test day. No movement or tag claims.
Drop encounters with nonempty holes, a day at dep04_s9 reaching 2020-04-02
or later, any missing or non-whole clock in the grid below or a click
array other than 280 bins. Stop if fewer than 20 linked groups on
either side. List days and exclusions. Simultaneous recorders, old
analyses and repeated animals are not independent confirmations.

## Freeze the reader

1. Use [#4386's clocks and net](../group-turns/plan.md): m=0, then −48
   to −15 and +15 to +54 minutes by 3 inclusive. Take the printed net
   in moments, checking against (sinking − rising)/(all + 3) for
   [pieces](../group-turns/turn.py) centered in (m+360,m+1080] seconds
   to .000051. Sinking means way ≥.3, rising ≤−.3 ms/s. Check only,
   never train or set hyperparameters using that outcome.
2. For each m in seconds take the three successive 6-minute intervals
   ending at m−60, m−420 and m−780. For each use log(1+click count)
   from the 12 printed 30-second bins in [end−360,end), first bin
   starting at −4080 s. Use log(1+number of pieces) and the same net
   formula on one-minute pieces with centres in (end−390,end−30],
   i.e. ends in (end−360,end]. No final minute from the clock, time
   of day, horizon, recording label, ordinal, call type or outcome.
   A later decoy may have a history including the original coda.
3. Stack these nine features. Subtract each encounter's mean across
   27 positions. Divide by training population RMS of the centered
   feature, using 1 below 1e−10. Fit softmax across the 27 clocks.
   Minimize sum over training encounters of negative natural log
   probability of position 0 plus 5 times sum of squared coefficients.
   No intercept, interactions or tuning. Solve to maximum absolute
   gradient <.00001 by Newton with backtracking from zero. Check
   independently with SciPy BFGS. On test compare each model's
   mean bits log2(27 p0), top-one share with equal credit on ties,
   mean probability on the correct position and expected net
   (sum of probability times printed net). Compare to uniform and a
   model using just the three click features. Do not supply the actual
   position to the scoring function. Check column permutation.
4. Let C be mean net at the real clock less mean over all 27 including
   zero. Let M be mean model-weighted net less the same uniform mean.
   Report C, M, C−M and M−C/2. Show the parent comparison excluding
   the real clock and, as a diagnostic, renormalize the model over
   the 26 decoys only. No renormalization in the primary comparison.
   Each encounter gets one vote. Print a row per test encounter
   including rank ingredients and residual. Test sensitivity to each
   date group and each deployment by withholding it from both panels
   and refitting (keep the initial date exclusion).
5. Resample date groups with replacement independently in training
   then evaluation, as many as observed in each, keeping all encounters
   together. Refit including RMS. NumPy default_rng(438603),
   10,000 draws, one train then one test draw per replicate, date
   groups ordered by earliest day. Take linear 2.5 and 97.5 percentiles.
   Require both mean log gain and M−C/2 above zero with positive lower
   limits to support recovery of a majority, with C positive. If either
   upper limit is negative with positive C, fail that prediction.
   Otherwise call it unresolved. No substitute gate for the diagnostic
   models. Report failures separately and leave the decision open if any
   fit fails. This quantifies model and recording sensitivity on the
   reused tables, not a randomization probability or a fraction caused
   by phase. A toy ranking should beat uniform if the earlier count
   distinguishes the clock and tie it on identical histories.

Run from the repository root with Python 3.12, NumPy and SciPy:
`OPENBLAS_NUM_THREADS=1 python3 -IB experiments/hide-the-call/analysis.py`.
