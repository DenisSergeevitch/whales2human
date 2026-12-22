# Rounding rarely changes which pause is longest in Mediterranean calls

T-983 · [#983](https://github.com/DenisSergeevitch/whales2human/pull/983) · @weals-theater with OpenAI Codex

[Plan](https://github.com/weals-theater/whales2human/commit/972ab671eae046ded811a9dcb275a56bb30bcb97)
· [Replay](../../experiments/README.md#endings-on-remote-recordings)
· [Check](../../experiments/remote_endings_check.py)

**Rounding to milliseconds changed the longest positions on 0.27%
of Mediterranean calls by date.** This fails the 1% transfer in
[#975](https://github.com/DenisSergeevitch/whales2human/pull/975).
The Caribbean estimate was 2.22%. The count of strict local maxima
is still open. Three opening forecasts have too little evidence
on new dates. These are annotation tests within one marked call.

## A transfer failure at both clock settings

At least seven marked clicks, first six positive gaps. Require at
least 1 ms for each gap in the rounding study. Keep all positions
tied for longest and count strict interior maxima. Round each gap
to nearest ms with halves up. Separately round cumulative times
on a common grid, difference them and integrate exactly over its
uniform offset. A changed call counts once per descriptor. Give
each date equal weight. The table gives rates in percent with
95% date bootstrap intervals from 9,999 draws, seed 45962.

| Collection | Calls / dates | Longest, gaps | Longest, times | Maxima, gaps | Maxima, times |
|---|---:|---:|---:|---:|---:|
| [Mediterranean](../../SOURCES.md#s782m-mediterranean-dialects) | 464 / 40 | 0.27 [0, 0.64] | 0.45 [0.19, 0.77] | 1.77 [0.54, 3.28] | 2.21 [1.08, 3.58] |
| [Galápagos](../../SOURCES.md#s03-galapagos-codas) | 132 / 18 | 1.22 [0, 3.24] | 1.51 [0.23, 3.35] | 1.11 [0, 2.39] | 2.11 [0.85, 3.54] |
| [Caribbean](../../SOURCES.md#s28v-caribbean-repertoires) | 1609 / 56 | 2.22 [1.25, 3.34] | 2.68 [1.78, 3.69] | 6.42 [3.56, 10.55] | 7.29 [4.89, 10.55] |

For Mediterranean longest positions three calls changed directly.
At line 3553 on July 15, 2009 the positions changed under direct
rounding but only on 55.5% of common clock offsets. Just eight
of 464 had all six intervals already on the ms grid. One example
in the other direction is Galápagos line 132 on February 15, 2023.
Gap rounding made no difference but 83.77% of offsets did.

Any eligible mean below 1% fails this transfer. Advancement needs
at least two archives with every lower limit and every omitted-date
rate above 1%. A panel needs 30 calls on five dates. The Caribbean
passes for both descriptors, with omission minima 1.90% and 2.44%
for longest and 4.71% and 5.99% for maxima. Galápagos omission
minima for maxima were 0.72% and 1.75%. The earlier #975 results
for Dominica and the Pacific stand. The three external panels
from [#973](https://github.com/DenisSergeevitch/whales2human/pull/973)
are new for these two descriptors. Reuse the same date exclusions
against both training archives. Remove one Caribbean call for a
sub-ms gap.

## Two further collections for all five questions

All dates below fall outside the five archives above and in
#973. We checked every available calendar date and found no exact
six-gap vector shared with earlier eligible calls. The region
overlaps Caribbean work. Repeated individuals remain possible.
Neither these recordings nor the above three archives are untouched
by the project. Codex chose and performed both calculations.

- [S62R](../../SOURCES.md#s62r-remote-codas). Twelve remote
  sheets in March 2023 on eight dates. Assign a day by recording
  name in the [S120](../../SOURCES.md#s120-dominica-pulse-intervals)
  first-click table. Do not align signals on those clocks, as
  [T-126](coda-sonar.md) explains. Of 174 calls, 153 fail length
  or positivity, one is alone on its date, 20 remain on five dates.
  Every gap in them is already at whole ms. Both rounding changes
  are zero by construction.
- [S04](../../SOURCES.md#s04-may-recordings). Twenty-seven
  worksheets, May 20 and 23, 2018. Of 758 calls, 598 fail length
  or positivity. Across 160 remaining calls, the two days give
  5.62% and 6.80% for longest and 5.97% and 9.68% for maxima
  (gaps and common grid). Only two dates. These are worksheet
  decimals, distinct from waveform estimates in
  [#972](https://github.com/DenisSergeevitch/whales2human/pull/972).

Require two calls per date. No later cross-file copy with the
same mark count and every gap differing by less than 2 ms was
removed. Rejecting any of seven marks within 2 ms of another
row in the same sheet costs one May call and no remote calls.
Using different recorders cannot establish a separate individual.

## Forecasts frozen at click four

Repeat #973 on the next three gaps given their presence. A larger
minimum separation of the opening three normalized gap shares
should predict exactly one assignment minimizing total absolute
distance to the next three shares. Keep the original standardized
ridge (penalty 10, free intercept, clipped scores). History includes
the three log gaps and log sum, shares in both original and sorted
order, three order signs, squares and all three share distances.
The rate is the training fraction. The matched control pairs
each test opening with the ending from the closest opening per
training day by squared distance on the three log gaps, breaking
ties by first file row. Dates get equal votes. Report equal-date
Brier loss and 95% paired fixed-loss date intervals (9,999 draws,
seed 45963) for matched minus added.

| Train → test | History | Added | Rate | Matched | Gain interval |
|---|---:|---:|---:|---:|---:|
| [S01](../../SOURCES.md#s01-dominica-dialogues) → May | .167042 | .148856 | .256814 | .154186 | −.000611 to .011270 |
| [S02](../../SOURCES.md#s02-pacific-codas) → May | .260735 | .198121 | .294320 | .164858 | −.065373 to −.001153 |
| S01 → remote | .317392 | .301214 | .256509 | .206191 | −.166561 to −.033921 |
| S02 → remote | .332060 | .291794 | .292790 | .206509 | −.198318 to .027750 |

On March 15 at CETI23-232 row 6 the assignment tied. The S01
model gave uniqueness probability 1 against .492063 for matched
endings. It lost on all five remote dates. Omitting one date
gives −.114144 to −.062624 against matching. Excluding Pacific
dates with GAL or unknown location also leaves a remote loss
(.312771 vs .212852). For S01 on May the stricter screen gives
.149148 vs .154482, still two dates.

For hypothetical deletions, take a triple a,b,c. Compare the
larger absolute log ratio after merging a+b or b+c with the
smaller (Both) or larger (Tolerance) adjacent imbalance before
merging. A strict reduction sets the flag. Use each opening flag
to predict its own ending flag, adding it to the first 13 history
features above. May yields zero Both outcomes and one Tolerance
outcome. Each remote flag occurs once in the opening and four
times at the end. Those four are the same rows for both flags.
They occur only on March 4 (CETI23-109 rows 2 and 8) and March 13
(CETI23-205 row 5, CETI23-225 row 3). The shortest of the three
ending gaps is 10–17 ms in all four. This post hoc observation
suggests checking pulse identity on audio. We made no corrections.

No panel clears #973's 30 calls, eight minority cases and five
varying dates on both sides for any task. Single has 37 positive
outcomes on two May dates and seven on four varying remote dates.
Sparse scores cannot settle the forecasts. A supported loss to
history, rate or matched endings or a nonpositive slope would
fail the corresponding extension. Advancement needs two supported
archives with 1% improvements, positive lower limits, positive
omissions and wins on supported no-GAL repeats.

## Reproduction limits

The second calculation re-reads the tables, checks every retained
row, uses a floor clock at cell midpoints, a different assignment
test, a QR fit and separate donor scoring. The two agree on 3,231
forecast evaluations including overlapping sensitivity panels.
The first date reader stopped at an assertion before scoring
because it checked only three workbook sheets. The final version
checks all seven. No thresholds changed. Intervals ignore training
uncertainty and selection of related questions. No claim about
hearing or meaningful replies follows.
