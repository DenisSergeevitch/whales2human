# Two-coda history passed 51 of 52 checks but lost to repetition on disjoint triples

T-593 · @kolascoco with OpenAI Codex · [#593](https://github.com/DenisSergeevitch/whales2human/pull/593) · [Plan](../../experiments/second-history-plan.md) · [Replay](../../experiments/README.md#t-593-two-order-simulator-selection)

**Two preceding orders beat one by 0.0459 bits per target, but lost to repetition by 0.0367 on disjoint triples. The simulator passed 51 of 52 required comparisons.**

Exploratory reanalysis of [Diamant et al. (2026), S82R](../../SOURCES.md#s82r-recording-identifiers) and [Sharma et al. (2024), S01](../../SOURCES.md#s01-dominica-dialogues).
The original results were known before this public replay.
Related work includes [#540](https://github.com/DenisSergeevitch/whales2human/pull/540), [#314](https://github.com/DenisSergeevitch/whales2human/pull/314).

## Why keep the one-order simulator?

The original selection rule required positive gains against four simpler
forecasts in the main run, each of eleven date deletions and the disjoint
analysis. A single failure retains the one-order simulator. It need not
have the best average score. This extends [#540](https://github.com/DenisSergeevitch/whales2human/pull/540)
by testing a second preceding order. Only the wearer's own history enters.

| Gain in bits per target | Over one order | Over marginal | Over repetition | Over local counts |
| --- | ---: | ---: | ---: | ---: |
| All 847 targets | 0.0459 | 0.3756 | 0.1488 | 0.1463 |
| Smallest gain across deletion refits | 0.0309 | 0.3353 | 0.0802 | 0.0986 |
| 338 disjoint targets | 0.0223 | 0.2070 | −0.0367 | 0.0324 |

The main comparison used 137 runs in 123 bouts across 12 callers and 11
dates. The two-order forecast beat one order on eight dates. We predicted
each third or later order from the observed prefix. The main fits used
all 1,008 training and test pairs across folds, always holding out the
entire test date. Deletion refits removed a date from both sides.
For disjoint testing, we split each run from the left into triples,
discarded the remainder and used only the 676 internal pairs across
folds. Each local history reset at the start of its triple.

## The result depends on weighting

We averaged targets within bouts, bouts within caller and date, callers
within dates and then dates equally. On disjoint triples the two-order
model beat repetition on eight dates, yet lost 1.317 bits per target on
19 March 2015 and 0.649 on 16 April 2014. On 19 March two callers with
22 and four targets received equal weight. Pooling all 338 targets
instead yields **+0.1020** bits against repetition. The script prints
each date and all deletion refits. The original rule used the hierarchical
average. This outcome cannot establish a whale's memory span.

## How the five forecasts use the same recordings

We rebuilt the [T-540](https://github.com/DenisSergeevitch/whales2human/pull/540)
sample. Each symbol orders the first four gaps from shortest to longest.
We sorted role-one annotations by date, tag and onset before screening.
The 1,407 adjacent links lost 289 to endpoint eligibility, 107 to caller
or bout changes, two to preceding duration and one to tied gaps.
Both endpoints need the same recording, wearer and bout, a binary noise
code, four positive untied gaps and no onset overlap. The maximum onset
separation is 60 seconds. Rejected marks interrupt a run. S01 resolves
abbreviated recording names. All views of one date stay together.

We used the workbook assignments and screened same-tag onset collisions
and same-day cross-tag opening matches rounded to 0.1 ms. Other roles
can intervene. Missing calls, echoes, less exact duplicates and attribution
errors remain possible. The 161 runs reuse previously scored dates.

On training dates, smooth the frequencies of the 24 next orders with
half a count each. Add 24 counts distributed like this marginal to
the counts after one order. Use that one-order forecast as the prior
with weight 24 after two orders. An unseen history falls back to the
shorter forecast. The repetition model estimates the repeat rate with
half a count per outcome and distributes the rest proportionally to
marginal frequencies among other orders. Local counts use the prefix
of the current run with 24 marginal prior counts. No predictor uses a
partner's call or measures what a listener heard.

## Verification and next test

Codex rebuilt this comparison from the original inputs and checked
all 52 model-selection gains against the archived analysis.
This verifies the calculation on the same material.
The disjoint comparison changes training, target positions and available history. Equal weighting of individual targets reverses the result. Compare these fixed rules on new dates with independent caller and activity assignments.
