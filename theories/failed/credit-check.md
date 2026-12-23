# T-650 · Two recorders agree, yet neither tag credits its wearer

**The votes agreed and issued 142 names. In 59 of those cases both
recorders marked the series as someone else's.** Take
[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
lines 2051 and 2336, header counted. The two medians of pulse spacing
inside a click are 3.3000 and 3.3583 ms. Both favor B's reference
(3.3500 ms) over A's (3.4583 ms). Both focal marks are zero.
An untagged caller, a measurement effect and an annotation problem
remain possible. Agreement alone cannot tell us which.

[Plan](../../experiments/credit-check-plan.md) ·
[Further checks](../../experiments/credit-check-followup.md) ·
[Replay](../../experiments/README.md#pulse-votes-on-two-tags)

## What changes when both tags have a vote?

[Voice marker](../current/voice-marker.md) checked a physical clue to
caller attribution. [#479](https://github.com/DenisSergeevitch/whales2human/pull/479)
checked two-way bouts against fitted thresholds.
[#606](https://github.com/DenisSergeevitch/whales2human/pull/606)
found putative replies marked nonfocal on both tags. Here we try to
recover the local annotation after each coda ends, using only earlier
focal series for references. Both tags measure **one event**.
Neither the timing match nor the reference certifies the source.

| Date and tags A/B | Eligible A/B/neither | Both right / issued | A alone right | B alone right | Issued on neither |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014, 119a/b | 4/11/14 | 9/10 | 9 | 9 | 0 |
| 19 Mar 2015, 078a/c | 3/0/1 | 3/4 | 3 | 3 | 1 |
| 31 Mar 2015, 090a/b | 59/12/81 | 48/106 | 42 | 35 | 56 |
| 1 Apr 2015, 091a/b | 12/15/2 | 20/22 | 17 | 21 | 2 |

Each single recorder gets the same number of answers on each date
as the joint rule. Compute precision among answers on each date,
then average the four dates. Agreement gives **75.30%** against
**70.47%** and **73.37%**. The advantages of 4.82 and 1.93 percentage
points both miss the planned five. Drop a date and they range from
+1.89 to +6.43 and −1.52 to +4.09 points respectively. The comparison
with B reverses without 31 March. The more frequent wearer on each
date, answering in random positions, gives 50.87% in expectation.

Pooling answers instead gives only **80/142** correct for agreement.
There were 214 eligible decisions. We withheld 72 names due to 42
disagreements, one tie and 29 agreements outside tolerance. On the
116 single credits the joint rule took 83, misnaming A as B on three
pairs (2038/2323, 2040/2325, 3545/3639). On the remaining 98 neither
credits it chose A 23 times and B 36 times. Scoring only the single
credits raises equal-date precision to 96.50% vs 96.25% and 95.00%.
That comparison assumes in advance that one of the wearers has credit.

## Matching and safeguards

- Start with all 3,933 series from the Dominica Sperm Whale Project,
  retagged by Assayag and colleagues. Same date, different tags,
  equal counts ≥4, complete positive gaps, each within 2 ms.
  Require a unique match each way and veto shapes matching a third
  tag. Order tags alphabetically. No pulse or credit enters timing
  matching. Of 308 reciprocal links, 279 had an earlier reciprocal
  link within 60 s on both clocks, with start offsets agreeing
  within 100 ms. Shifting the offset by ±5 s gave zero in each test.
  This constrains timing, with no direct-path or echo verification.
- Exclude 43 double credits, seven unclassified pairs and 15 lacking
  enough history. No further loss to the release or pulse checks.
  This leaves 214 linked codas with 1,119 clicks on four dates.
  All recordings have prior uses, including the spent April 2015
  date. There is no training or new test population.
- A series needs at least three positive finite IPIs excluding 65535,
  up to the smaller of 40 and the click count. Use their median.
  On each recorder take the median of its own earlier focal medians,
  minimum three. Require complete positive gaps and an annotated end
  at least two seconds before the target on that clock. Discard any
  matching focal credit on the other tag meeting the same time guard,
  or any third-tag shape match. Apply the 30 s release guard from
  [dive.py](../../experiments/dive.py) to annotated ends. Neither
  view of the target contributes to its own references.
- Compare each target median to the same two wearer references. Answer
  only when both pick the same nearest one without a tie and each
  distance is at most 0.10 ms. A single recorder ranks its non-tied
  votes by the difference between farther and nearer distances. Share
  weight equally across a tied cutoff. Matching answer counts uses
  the completed date, so this is a retrospective comparison.
  The support requirements held (20 answers, five on each of two
  dates, both directions overall and five eligible neither credits).

## Sensitivity and a stronger alternative

A 1 ms gap tolerance rebuilds 315 reciprocal links, as stricter
matching can also remove ambiguous competitors. Among 216 eligible
cases, 86/148 issued answers agree with the credits. Equal-date
precision is 75.64% vs 73.01% and 76.41%.

Requiring histories ending **30 seconds earlier** favors agreement by
more, 77.17% vs 59.47% and 50.51%. This planned sensitivity clears
the numerical criteria, but 29 April is down to two answers. The
joint rule gets both, A gets one and B gets neither. Pooled across
dates, only 68/129 answers are correct, with all 59 neither errors
still present.

After scoring, we matched both buffers on 206 common events and
2, 4, 103 and 20 answers by date, prioritizing the smaller worst
distance for joint votes. The joint scores were similar (77.42%
for two seconds and 77.17% for 30). The single-recorder scores by
margin fell from 71.97% and 75.51% to 59.47% and 50.51%. On the
primary sample at original coverage, simply picking each recorder's
closest matches gives 70.11% and **75.02%**, close to agreement.

The 62 joint errors span 14 pairs of recording IDs, at most 15 on
one pair. Only 12 of 142 issued answers have identical medians, 15
agree within 0.001 ms, including nine of the 59 neither errors.
The two views can share recording or processing effects. These
annotations may themselves use pulse spacing. Test on synchronized
recorders with independent localization of both wearers and nearby
third animals before using this cue to select a listener.
