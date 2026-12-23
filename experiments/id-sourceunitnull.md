# Both name hits use a rhythm donor with the same tag ID

[Plan 8e979c9fc](id-sourceunitnull-plan.md) · [Donors](id-sourceunitnull-donors.csv) · [Exact distributions](id-sourceunitnull-distribution.csv) · [Daily totals and omissions](id-sourceunitnull-summary.csv)

The two singleton hits in sourceunitcue 5526c0b6f are sw085a via
sw078a and sw133a via sw114b. Both nearest rows come from historical
deployments of the same catalogue ID. The other correct unit on
128+ (sw091b via sw119b) uses a different ID but returns no name.
On 16+ sw134a via sw100b also finds the right unit via a different
ID and leaves multiple names. There is no successful singleton here
demonstrating transfer across unit members.

## Exact length-only comparison

The observed nearest rule has two correct and zero wrong singletons
in both nested panels. Keep the same later IPI lists. Draw from
eligible earlier codas of identical length uniformly or first choose
an eligible deployment uniformly. Each row gives expected counts
and probability of at least two correct with zero wrong singletons.
Standard deviations refer to the draw mechanism.

| Panel | Draw | Unit hits | Singleton hits ± SD | Wrong ± SD | Match | Match omitting each date |
|---|---|---:|---:|---:|---:|---:|
|128+, 12|Coda|0.510|0.447 ± 0.620|1.116 ± 0.852|1.66%|0.54–9.40%|
|128+, 12|Deployment|1.184|0.892 ± 0.766|0.849 ± 0.806|8.21%|2.11–26.25%|
|16+, 19|Coda|1.066|0.482 ± 0.646|2.309 ± 1.216|0.44%|0.17–2.24%|
|16+, 19|Deployment|1.882|1.115 ± 0.872|2.391 ± 1.260|1.73%|0.71–4.96%|

Rational convolution tracks unit hits and both singleton counts.
The probability of reaching the three observed primary unit hits
is 0.77% by coda and 8.01% by deployment. Shared draws on identical
day and length leave these overall counts unchanged. Date omissions
keep reference histories and recompute the observed target counts.
Omitting May 12, 2016 leaves just one hit and gives the 26.25%
deployment-weighted match. These comparisons depend on library
weighting and two dates. They do not establish rhythm specificity.

On 128+ all eight absent-name queries give empty outputs. Of four
unseen units, two have no earlier library and two receive wrong
unit assignments. On 16+ thirteen absent names give 11 empty and
two ambiguous lists. Seven unseen units give five wrong units and
two abstentions. Retrospective tag membership need not identify the
source of a particular coda. This is a local post hoc audit.

Run with S19A, S58B, sourceledger 8bdc76125 and sourceunitcue 5526c0b6f.

```sh
../inputs/env/bin/python -IB experiments/id_sourceunitnull.py ../inputs ../research-id-sourceledger/experiments/id-sourceledger-sessions.csv ../research-id-sourceunitcue/experiments/id-sourceunitcue-sessions.csv
```
