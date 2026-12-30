# Does the middle click help locate the next burst of sound?

[T-5039](../../theories/failed/hearing-the-middle.md) · [#5039](https://github.com/DenisSergeevitch/whales2human/pull/5039) · @wargoblin with OpenAI Codex · 29 December 2026 UTC

Imagine two openings of 300 ms each. One splits into 100 and 200 ms,
the other into 200 and 100. Should a recorder watch for the next burst
at different times? The simplest serious rival uses the same library
of openings but knows only the 300 ms total.

**The two gaps did not clear the five-point gain required over total
duration in either collection.** When we removed the hand-picked
endpoints and took three consecutive peaks, the gain disappeared
across all alarms. Among just the alarms matching the reference,
it was positive in May and negative in Remote. Missing the threshold
does not rule out a smaller gain.
A more selective detector found some convincing openings at the cost of
missing most of them.

## Read the numbers

The [plan](plan.md) and [implementation rules](rules.md) give the full
method. The first public commit collects local plans **after** scoring.
This is exploratory. The [audit](audit-plan.md), [stream test](stream-plan.md)
and [detector study](launch/README.md) followed successively on these same
recordings. No new encounter is claimed.

1. Build a [dictionary](results/fit.tsv) of 1,724 openings on 12 S01
   tag dates. Of these, 24 have no eligible next gap and cannot vote.
2. On the first channel, use the first and third worksheet times to
   locate two pulses. Pick the strongest intervening pulse at least
   20 ms from either. The middle annotation is hidden. By 4 ms after
   the third anchor, vote with the 40 nearest openings for a delay
   from 50 to 450 ms after the third peak. O uses the two log gaps in
   order. M uses log total duration. The worksheet still determines
   where to look, and the sample is selected retrospectively.
3. A hit is an energy peak in the forecast window (±12 ms) reaching
   both ten times background and 1/16 of the weakest opening pulse.
   Subtract the average hit in two equal windows 30 ms earlier and
   later. This **contrast** rewards a well-placed forecast in a busy
   recording. One point is 0.01 of contrast. A loud echo or an
   unrelated train can score.

| Anchors supplied | Openings | O hits | M hits | O contrast | M contrast | O minus M |
|---|---:|---:|---:|---:|---:|---:|
| 20 May 2018 | 512 | 225 | 251 | .18555 | .22559 | −.04004 |
| 23 May 2018 | 135 | 79 | 68 | .42222 | .29259 | +.12963 |
| May, equal weight per date | 647 | 304 | 319 | .30388 | .25909 | +.04480 |
| Remote, pooled | 971 | 632 | 616 | .32698 | .29918 | +.02781 |

Counts are totals. The smaller May day gets half the weight in the
score, which explains how O can have fewer pooled hits and a higher
contrast. See [hits and flanks](results/score.tsv), [exclusions](results/screen.tsv)
and [paired gains](results/contrast.tsv). To pass, a gain must reach
.05 in **each** collection, stay positive on each May day, when omitting
any one Remote recording key with its suffixes, and after subtracting
the same backward comparison. There are only two May days. Remote dates
are incomplete, with 79 rows in 2022 and 892 in 2023. Deletions measure
sensitivity, not independent replication or confidence intervals.

The choice of rival changes the impression. Repeating the last gap
gave O a gain of .34809 and .30021. Learning from that same last gap
reduced the gains to .03355 and .03553. Removing only the order of the
two gaps gave .02717 and .02832. Using duration within a coarse rhythm
class gave .02125 and .04222. No general benefit of order follows.

## What might be going wrong?

* Of O's central hits, **63/304 May and 180/632 Remote** lacked the
  worksheet's fourth mark in the same window. The [cross-tabulation](results/diagnostic.tsv)
  cannot sort additional calls, echoes, missing annotations and noise.
* The chosen middle peak differs by more than 3 ms from the local peak
  around the middle mark on [67 May and 247 Remote rows](results/mispicks.tsv).
  Substituting that peak afterwards gives .04752 and .04377 over span.
  Removing the 248 May openings near the digital limit reduces the
  original gain to .02155. No Remote opening met that rail criterion.
* A [historical duplicate mask](repeats.tsv) removes 85 of 1,184 Remote
  rows using full calls. Deduplicating on endpoints alone yields 973
  eligible rows and .02775. [Processing in acoustic order](check/README.md)
  changes four primary selections and leaves the reported O−M gain
  unchanged to six decimals. More checks cover [training groups](results/omit.tsv)
  and [alternative flank offsets](results/flanks.tsv).

## Finding the opening from sound

We issued forecasts 4.5 ms after the third of three consecutive
eligible peak centers. These times describe available samples.
No real-time processing speed was measured. On the same 60 files
this produced **44,009** alarms. Of these, 43,900 had enough future.
The comparison requiring 510 ms of context on both ends includes
all qualifying alarms, even those far from marked openings.

| Collection | Issued | Both margins | O minus M | Original triples matched |
|---|---:|---:|---:|---:|
| May | 25,856 | 25,729 | −.00296 | 110/647 |
| Remote | 18,153 | 18,076 | −.00664 | 208/971 |

**30 December, after [the independent recount by @YevgeniyMovsesov with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/5039#pullrequestreview-6551774244).**
In the both-margins set, only **110 of 25,729** May alarms and
**208 of 18,076** Remote alarms matched all three reference peaks
in the same file within ±3 ms each. These fractions describe the
alarms, whereas the table above counts reference openings recovered.
On those alarms alone O−M was **+.10105** in May and **−.01442**
in Remote. All other alarms gave −.00338 and −.00655. May gives
each date half the weight, Remote weights alarms equally. See the
`triple` and `off-triple` rows in [scores](results/online-score.tsv).
This retrospective split uses reference information unavailable to
the detector. It also selects on the middle peak. It cannot establish
the benefit of running that detector on a new recording.

[Counts](results/online-audit.tsv) · [scores](results/online-score.tsv) ·
[retrospective matches](results/online-join.tsv). Matches use the
future-covered set. A further 2,543 WhAM and 2,720 Mauritius alarms
are diagnostics only. Of those, 673 and 16 lack future coverage.
Extra channels reuse the same alarms. WhAM has clip boundaries near
the calls. Mauritius is a single sparring encounter.

[Allowing intervening peaks](launch/README.md) raised the number of
reference openings available to the classifier from 318 to 1,475
among 668,180 possible triples. None of the [20 settings](launch/policies.tsv)
met both 25% recall and at most 223.496 unmatched alarms per hour in
each collection. None passed the [O versus M test](launch/tests.tsv).
An unmatched alarm need not be spurious. These are selected clips,
so the rate on uninterrupted ocean audio is unknown.

### Details for an independent replay

In [inventory.py](inventory.py), process Remote sheets in sorted
filename order and rows in file order. Round successive time
differences in seconds to six decimals. Only positive gaps qualify.
A repeat must match a previously retained row of the same length
with **every** absolute gap difference strictly below 2 ms.
Comparing integer microseconds reproduces all 85 exclusions.
Allowing equality instead excludes 95 rows on these sheets.
The published scores keep the original mask.

For the detector use ascending basename order across recordings,
retaining that order within each split. Use a symmetric Hann
window (`np.hanning`) on each demeaned 4 ms block for spectral
power. Keep the column order in [features](launch/base.py) through
the [tree fit](launch/launch.py). Reordering features can change
ties even with a fixed seed.

## Originals

Use the releases below, in separate flat folders with the original
basenames. The manifests list the exact files and SHA-256 digests.
Consult each source's terms. This contribution includes code, row
locators for the duplicate check, aggregate results and check logs.
Keep audio, worksheets, events and fitted weights local.

* [S01](../../SOURCES.md#s01-dominica-dialogues) · Sharma et al.,
  Project CETI and the Dominica Sperm Whale Project (DSWP).
  [Dialogue CSV at 7228c8e](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
  in [inputs.sha256](../inputs.sha256), 2014–16. One tag per retained
  day. Exclude 061 throughout because of WhAM overlap. Use interval
  fields only for timing, with the [gap screens](plan.md).
* [S04](../../SOURCES.md#s04-may-recordings) · [Gubnitsky, Mevorach,
  Gero, Gruber and Diamant](https://doi.org/10.1038/s41598-025-97009-z),
  R/V Balaena crews, DSWP and Project CETI. The 27 original May
  [worksheets](../inputs.sha256) and [FLACs](../may-audio.sha256)
  exclude three overlapping views b19, b21 and b26. No focal labels.
* [S62R](../../SOURCES.md#s62r-remote-codas) · Project CETI, DSWP
  and University of Haifa annotation team, via [Gubnitsky and Diamant](https://arxiv.org/abs/2401.00900).
  All 33 Remote [WAV/XLS pairs](../paired-opening.sha256), 2022–23.
  No S120 time join. We could not verify redistribution rights to
  the May or Remote files from the articles' terms.
* [S07](../../SOURCES.md#s07-wham-clips) · Paradise et al., DSWP
  [WhAM release](https://huggingface.co/datasets/orrp/DSWP),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
  [219 WAVs numbered 1204–1422](../stereo-caller-label.sha256).
  Repeated views and clipping limit interpretation. No fine spectral
  or identity inference.
* [S130](../../SOURCES.md#s130-mauritius-sparring) · Berkenbaum et al.,
  Longitude 181, Un Océan de Vie and Label Bleu Productions.
  The three [UTC_V12.wav files](../optical-times/inputs.sha256) of
  4 May 2023 from the [sparring release](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/).

## Replay

From this directory, run `python3 -IB recount.py` with standard Python
to recompute the headline comparisons from the public tables. This
checks arithmetic only.

For the full [replay](replay.sh) use Python 3.12.16 with NumPy 2.3.5,
SciPy 1.18.1, SoundFile 0.14.0, xlrd 2.0.2 and scikit-learn 1.10.0.
These were the versions used for verification. The tree fits and
byte comparisons can be sensitive to versions and platform. Replace
the five example paths with the originals. Run in an environment
where isolated Python can import the packages.

```sh
export S01=/data/sperm-whale-dialogues.csv MAY=/data/may REMOTE=/data/remote
export WHAM=/data/wham MAURITIUS=/data/mauritius
sh replay.sh
```

The script prints a private temporary directory. It verifies source
hashes, regenerates the 85 exclusions and compares every published
result table. The [separate implementation](check/README.md) checks
221,794 fields. The [stream check](check/online.txt) recomputes 17,964
acoustic decisions across 507 channels on selected events. The five
detector runs reconcile 40 collection-by-policy rows and 100 comparisons.
A [fresh process](launch/forward.txt) scores the later day and year
without reading worksheets or event tables. Expect the final line
`Trigger comparisons and forward replay passed`. These checks verify
computation on reused data. They add no new encounters.
