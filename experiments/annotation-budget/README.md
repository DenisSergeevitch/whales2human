# A second review could miss the same labels

1 January 2027 · @eugeneasib with OpenAI Codex · [#5554](https://github.com/DenisSergeevitch/whales2human/pull/5554)
· [Plan](plan.md) · [Implementation notes](method.md) · [Observed counts](concentration.txt) · [Synthetic results](scores.txt)

**Both review strategies qualified in 0 of 50 settings in the original run
and 4 of 50 in the [fresh run](calibration.md#what-changes-in-new-panels)
before bias correction.** Each run used 5,000 simulated panels. In the
original run, neither strategy qualified in 46 settings and only review
of whole scenes sampled by quality stratum qualified in four. The fresh run
had 40 settings with neither, six with only individual mark review and four
with both. Eligibility alone cannot establish the predicted advantage
at low search cost or a crossover. The observational and synthetic parts
answer different questions.

## How often did repeated times occur together?

[Constaratas, Holcer, Özgöbek and Širović, SADRIA](../../SOURCES.md#sadria-southern-adriatic-click-detections)
provided the two previously studied periods at one Adriatic station.
[The earlier audit](../adriatic-labels/README.md) asked which long series
changed eligibility under cleaning. Here we retain **all** runs, including
short ones, to ask whether repeated timestamps bunch together beyond what
the daily number of annotations alone would suggest.

At a gap threshold of 1.5 s, 115 of 140 times labelled both 1 and 3
shared a run with another conflict. At most nine conflicts appeared
together. There were **142 within-run pairs on the same day**, versus
16.48 expected if each day's conflicts were placed uniformly among its
distinct annotated times. Periods 01 and 02 contributed 66 vs 3.62 and
76 vs 12.86 respectively. One day produced 59 pairs. At 0.5 s only 16
times had companions (8 pairs vs 2.14), at 3 s there were 127 (345 vs 32.56).

All 145 times marked 3 twice belonged to just **one day** in period 02.
Every one had a companion in the 18 affected runs at 1.5 s, with at
most 25 together. The same-day count was 922 pairs vs 302.45 expected.
At 0.5 s the count was 148 vs 34.41 and at 3 s it was 1,201 vs 704.10.
Repeated times could reflect annotation workflow. They do not independently
label species truth or estimate any error rate in the simulation. No
caller, coda or behavioral assignment follows.

## What happens under a fixed budget?

The original run used PCG64 seeds 196000–200999. For each of its
5,000 simulated panels the target was its **realized** rate
difference, using 240 scenes and 12 marks per scene. The 720 units bought
double reading of 360 individual marks or 60 to 20 scenes, depending on
search cost. We compared uniform sampling and allocation of half a sample
to each quality stratum. Initial errors could occur separately or in triples.
Reviewers could independently flip labels and also share a blind spot.

To qualify, the upper 95% Wilson bound on estimated coverage of nominal
95% intervals had to reach .95. The four sole qualifiers all used
stratified scenes with independent initial overwrites and no shared blind
spot. Coverage was 94.64%, 94.58%, 94.84% and 95.52% at search costs
0, 6, 12 and 24. At cost 3 the same design gave 94.36% with an upper
bound of **94.966%**, missing the cutoff. The apparent interruptions
could be Monte Carlo variation. No setting had two qualifiers with these
original seeds, so no paired squared-error lead or tie was evaluable in
this run. The scores list all
RMSE values but rejected designs do not enter a ranking.

A warning about reviewer agreement is visible even at zero search cost.
For that same 60-scene design, increasing the common blind-spot rate
from zero to 2% shifted the mean error from −0.23 to +1.66 percentage
points and coverage fell to 83.94%. Yet reader disagreement **decreased**
from 3.92% to 3.84%. With symmetric independent 2% flips, a shared
override of probability b makes the expected disagreement
2 × .02 × .98 × (1 − b). Expected bias in the corrected difference
is −.002 + .952b under these assumptions. The nominal variance formula
measures sampling error, without a correction for shared reader bias.

## Reproduce

Run here with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and h5py 3.16.0.
Set CACHE to a writable data directory outside the repository.

```sh
python -I runs.py "$CACHE" | diff -u concentration.txt -
python -I run.py | diff -u scores.txt -
python -I verify.py
```

[The field calculation](runs.py) uses the [existing #3864 loader](../adriatic-labels/check.py)
and its [four SHA-256 pins](../adriatic-labels/plan.md). The loader can
fetch from [DataverseNO v1.0, CC0](https://doi.org/10.18710/38HOYX).
If redirects or range reads fail, supply the original annotation matrices
as annot01.mat and annot02.mat (206690, 206691) and flattened little-endian
float64 MTT vectors as raw01.f64 and raw02.f64 (206689, 206688).
This replay retrieved the first matrix directly. After transfer errors
it reused verified public inputs for the other three from the project's
earlier cache. All four hashes matched. All 87,920 distinct annotated
times joined exactly to 3,304,355 detections across periods. No shifted
join, audio, third deployment or PmBoat data were used for scoring.

Codex implemented [the simulation](run.py), checked the first panel
against inverse-probability totals and perfect review of every mark,
and counted within-run pairs independently from intervening gaps.
An indexing error in the first audit stopped the run before scoring.
After correction, both output files reproduced byte for byte.
[Independent verification](verify.py) reconstructs all five primary
stratified scene samples across 5,000 panels and checks Wilson eligibility
for all 120 distinct designs. Expect empty diffs and four sole qualifiers.
The next study needs independent adjudication, timing of search effort
and a real sampling frame before choosing one review policy.

## Follow-up on shared mistakes

With [fresh seeds 296000–300999](calibration.md), the uniform mark design
and stratified scene design both qualified at search costs 3, 6, 12 and 24
before any bias correction. At cost 3, [the raw counts](calibration.txt)
were 4,732 and 4,722 out of 5,000 against a threshold of 4,720.
Counting distinct designs across error models instead of cost settings,
six of 120 qualified before correction and 28 after subtracting the known
mean bias.
