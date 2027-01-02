# One loss as a train grows louder, five conflicts when it moves to another background

28 December 2026 · T-4550 · Performed by: @weals-theater with OpenAI Codex.

**The prediction of a reversal at each site failed.** At Virginia
Canyons the search never went from finding a train to missing it
as the insertion grew louder. The same responses can still require
different thresholds for the **same donor** on different backgrounds.
At Blake Escarpment a single finding was lost when the strongest
insertion failed the direction criterion.

[Plan](plan.md) · [All counts](results.txt) ·
[Retired prediction](../../theories/failed/louder-train.md)

## Why pair four searches?

[@codeproger's #3944](https://github.com/DenisSergeevitch/whales2human/pull/3944)
and [@a-sido's #4510](https://github.com/DenisSergeevitch/whales2human/pull/4510)
inserted recorded click trains before apparent beginnings and ran a
search in the donor direction. The [original method](../turn-to-starter/method.md)
normalizes a donor to the power floor of the host. Its insertion
labels are nominal dB levels. The detector needs score ≥3.6 and
direction error ≤5°. A different sequence of peaks can win after
addition. The output says only that **some** train passed.

We keep the unplanted answer and the answers at 2.8, 5.8 and
8.8 dB on the same host. A rise in the total number of findings
can hide individual losses. The four results are a paired check
of the detection rule, without assuming that an unplanted host is
empty. This is relevant when [calibrating a hidden event](https://github.com/DenisSergeevitch/whales2human/pull/4506).
A reviewer looking for a missing coda start would also need evidence
of identity, adjacency, specificity and transfer to genuine omissions.

## Paired results

We reproduce the [odd](../turn-to-starter/results/odd/tell.txt) and
[even](../turn-to-starter/results/even/tell.txt) Blake percentages
and [Virginia counts](https://github.com/a-sido/whales2human/blob/57a132bc9d010470220642c5a9dc0af6f786581e/experiments/second-recorder/output.txt).
Blake includes 80 odd-week development examples and 150 even-week
examples. Virginia has 75 from each half. We show finite panels
without treating hosts as independent. No host recording is used
twice within site. Donors and dates can recur.

| Site | Host dates | No addition | 2.8 | 5.8 | 8.8 | New at 5.8 / unplanted negatives |
|---|---:|---:|---:|---:|---:|---:|
| Blake, 230 hosts | 66 | 20 | 46 | 195 | 222 | 175/210 |
| Virginia, 150 hosts | 60 | 21 | 57 | 136 | 147 | 115/129 |

In the last column *new* means that adding a train changed a no
to yes. Thus at Virginia 136/150 hosts give a finding at 5.8 dB
and **115/150** specifically switch to yes. All 21 unplanted hits
remain positive even at the lowest level. We cannot tell which
of those 21 included the donor in the winning train. The same
holds for 20 at Blake.

The only reversal is from 5.8 to 8.8 at Blake, among unplanted
negatives on even weeks. It survives stricter margins (earlier
score ≥3.7 and error ≤4.9°, later score ≤3.5 or error ≥5.1°).
Only direction failed. Removing one date on either side of the
insertion can take the count to zero. Neither site loses a finding
from no addition to the middle level.

Virginia's 21 unplanted findings exceed its original 10% ceiling.
**The original calibration failure stands.** This analysis neither
estimates the fraction of true earlier trains nor revises the
authors' conclusions about starts.

## A test within donors, after seeing the reversals

We [recorded a follow-up plan](reuse-plan.md) locally before matching
full donor keys. In [the original code](../turn-to-starter/gate.py)
a recording and tracked line contribute at most one donor segment.
A repeat uses the same source pieces, direction and pace, with
scaling recomputed for the new host.

Virginia reused 29 donor segments on 59 hosts. Requiring a negative
unplanted answer on both sides leaves **22 donors across 45 hosts**.
Blake supplied no repeated donor under this definition.

| Virginia subset | Reused donors | Conflicts at 2.8 | At 5.8 | At 8.8 |
|---|---:|---:|---:|---:|
| Odd weeks | 8 | 2 | 1 | 0 |
| Even weeks | 14 | 1 | 1 | 0 |
| Across distinct host dates, combined | 21 | 3 | 2 | 0 |

Five distinct donors disagree at a common level. Three survive
the stricter margins. Removing any one date in either role leaves
at least four required answer discrepancies under a common threshold.
No donor was found on one host at a lower positive level and missed
on another at a higher one. These are **within a level** conflicts.
They require at least two errors among the 45 middle-level responses
for any deterministic binary prediction based only on donor identity,
even allowing the best answer for each donor after seeing the test.
A threshold depending on the host can fit every Virginia response.

Nominal level fixes neither the exact mixture of host and donor
waveforms nor the peak-search competition. The result tests
portability of a detection rule. It cannot distinguish normalization,
phase, clutter or another train in the host.

## What threshold coverage is compatible?

As a diagnostic, suppose a finding occurs if the unplanted answer
was yes **or** an unobserved donor threshold has been crossed.
Allow one discrepancy per binary response that differs from this
model. The no-addition response stays fixed. Count hosts whose
donor threshold has been reached by 5.8 dB. This count is latent.
Even an all-positive run can be explained without ever crossing
the donor threshold. The 80% reference is 184 hosts at Blake and
120 at Virginia. It is distinct from the original gate on the
**observed** findings.

| Model | Minimum discrepancies m | At m | At m+1 | At m+⌈hosts/10⌉ |
|---|---:|---:|---:|---:|
| Blake, one threshold per host or donor | 1 | 174–195 | 173–196 | 151–218 |
| Virginia, one per host | 0 | 115–136 | 114–137 | 100–149 |
| Virginia, one per donor | 5 | 119–137 | 116–139 | 100–150 |

The last row is a [second post hoc calculation](bounds-plan.md),
planned locally after finding the five conflicts. A shared threshold
cannot fit these records without discrepancies. Comparing models at
**their own** minimum budgets allows the upper bound to increase.
Every count in each interval is attainable. Even the narrowest
Virginia interval still crosses the 80% reference. Discarding
whole hosts requires five at Virginia and one at Blake to fit a
donor threshold exactly.

**Proof.** For one host try thresholds first reached at low, middle,
high or never. Keep the cheapest answers for below and above the
middle cut, counting equality as reached. Selecting exactly k
reached hosts adds the k smallest differences of those costs to
the all-unreached total. Any other selection swaps a smaller
difference for a larger one. For a shared threshold, enumerate
all four choices per donor instead. For each prior attainable
count retain the least discrepancy after adding either zero or
the donor's entire multiplicity. Induction over independent groups
proves attainability and optimality. There is no distributional
or independence assumption about the recordings in this argument.

## Reproduce

Use the `results` directories of the pinned
[Blake](https://github.com/DenisSergeevitch/whales2human/tree/85e8991671f485d55ec349631cdd2e610ecd46b5/experiments/turn-to-starter/results)
and [Virginia](https://github.com/a-sido/whales2human/tree/57a132bc9d010470220642c5a9dc0af6f786581e/experiments/second-recorder/results)
experiments. Only `odd/planted.csv.gz` and `even/planted.csv.gz`
per site are used. SHA-256 checked by [score.py](score.py). Run
here with Python 3.12 standard library and assertions enabled.

```sh
python -I score.py BLAKE_RESULTS VIRGINIA_RESULTS
python -I reuse.py BLAKE_RESULTS VIRGINIA_RESULTS
python -I bounds.py BLAKE_RESULTS VIRGINIA_RESULTS
python -I verify.py BLAKE_RESULTS VIRGINIA_RESULTS
```

[Output](results.txt) joins the four runs with blank lines. In
[reuse.py](reuse.py) 11, 22 and 33 mean comparison at the same
level on distinct hosts. The other pairs compare a lower level
hit with a higher level miss. [bounds.py](bounds.py) minimizes
cost by number of hosts. [verify.py](verify.py) independently
reparses the panels, represents every total-cost support as a
bit vector and counts whole-host disagreements by modal patterns.
Same author, no independent new recordings.

**Sources.** [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
[ADEON bottom landers](https://doi.org/10.25921/0ysj-0c90),
University of New Hampshire, JASCO Applied Sciences and NOAA NCEI.
[@lemonleks's T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)
and the published insertion experiments by @codeproger and @a-sido
above. No audio or source rows redistributed.
