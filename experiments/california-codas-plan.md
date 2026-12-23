# Plan: do NOAA's drifting buoys off California hold sperm whale codas?

@yesetsissenov with Claude Code (Claude Opus 5.6) · frozen before any held-out recording was opened · [files and split](california-codas-files.csv), chosen and committed first · [finder](california_codas.py) · [review](california_review.py) · [clan check](california_clans.py) · [development output](california-codas-development.txt) and [marks](california-codas-development-marks.csv)

## Question

**Do the buoys of PASCAL 2016 ([S285P](../SOURCES.md#s285p-pascal-recordings)) and CCES 2018 ([S279A](../SOURCES.md#s279a-california-current-audio)) contain sperm whale codas, in how many encounters, and with which rhythms?** The project has no codas from the California Current; the Pacific table ([S02](../SOURCES.md#s02-pacific-codas)) has none either.

**What is already done.** [#279](https://github.com/DenisSergeevitch/whales2human/pull/279), [#285](https://github.com/DenisSergeevitch/whales2human/pull/285), [#410](https://github.com/DenisSergeevitch/whales2human/pull/410), [#415](https://github.com/DenisSergeevitch/whales2human/pull/415), [#423](https://github.com/DenisSergeevitch/whales2human/pull/423) and [#443](https://github.com/DenisSergeevitch/whales2human/pull/443) timed regular clicks in these surveys. The open plan [#1429](https://github.com/DenisSergeevitch/whales2human/pull/1429) tests whether one whale's click pace follows another's. None looked for codas. We left all 64 files of #1429 out, never compute a click pace, and publish nothing about its question. Some of our other files come from the same dates.

**Dropped before scoring: the clan.** We also wanted to say which published Pacific clan the codas resemble. The method cannot tell. Given 5 to 80 published codas from an area it has not seen, it names the right clan about half the time and a wrong one in about four of ten cases. When the true clan is missing from the list, or the codas are a random mixture of clans, it still names one in about nine of ten cases. The rhythm rule below also keeps 93% of Regular and Plus-One codas but only 47% of Four-Plus and 54% of Rapid-Increasing ones. So no clan will be named, whatever we find.

## Recordings

- **Choice.** Published sperm whale click times ([S285A](../SOURCES.md#s285a-adrift-markers)) alone. Detections less than 24 h and 200 km apart, on any buoys, are one encounter. From each encounter: up to 80 two-minute files with published clicks, evenly spread, and the file after each.
- **Split.** Seed 20261222, within survey and size class: 27 encounters for development (621 files), 40 held out (997 files, 44 GB). Development was streamed twice, so all passes together come to about 97 GB. Only click tables and short clips are kept.
- **Unit.** The encounter. Codas within one are not independent.

## Finding a coda

`array_codas.py` supplies click matching, runs, coda and burst definitions, and planting. Two hydrophones hang one above the other, so a click has a delay of up to 6.5 ms: an elevation, not a bearing. A run is *likely* a coda if array_codas calls it a coda of 4 to 12 clicks and:

1. its clicks look alike (median correlation with the loudest at least 0.6), their delays spread by at most 0.05 ms, and their median share of energy above 12 kHz is at most 0.25;
2. its gaps fit published Pacific codas, all clans weighted equally, better than evenly spread gaps (log likelihood ratio at least 3);
3. it starts and ends at least 1 s inside the recording;
4. no earlier run within 8 s has the same gaps to 3 ms. That is an echo from the surface or the bottom, even at another elevation.

**Review by eye.** The finder alone is not enough: of 69 likely codas in development, the review called 57 dolphin trains or chance mixtures of regular clicks. So all likely codas are shuffled with up to 70 planted codas and up to 70 runs that failed only rule 2, numbered, and marked before the key is opened. A clip is a **coda** if at least four similar clicks stand in one row at one elevation, apart from other clicks there, without the same spacing going on before or after, and not inside a dolphin train. Otherwise it is **unsure** or **no**. Unsure clips are listed and never counted.

## What development showed

Earlier versions, all on development data: a rule without rhythm (as used off Hawaii) gave 139 candidates, and none was a clear coda by eye. The limit on high frequencies was first 0.2, then 0.25.

| 27 encounters, 621 files, 20.6 h | Marked coda | Unsure | No |
| --- | ---: | ---: | ---: |
| 69 likely codas | 1 | 11 | 57 |
| 69 planted codas | 64 | 3 | 2 |
| 69 runs that failed only the rhythm | 0 | 4 | 65 |

**The method works, and development holds almost nothing.** The one accepted clip sits among dolphin clicks and could be a mistake. Most unsure clips are even runs of 5 to 11 clicks at 0.25–0.33 s, which may be codas or fast click trains.

The finder kept 24% of planted codas at 9–12 dB over the noise and 43% at 18–22 dB, 36% overall, but only 14% of those with four clicks and 13% in the busiest encounter with many trials.

## Decision

**An encounter holds codas if at least four of its likely codas are marked coda.** Four, because mistakes happen: development gave one accepted clip in 621 files. At that rate the largest held-out encounter (160 files) would reach four with probability 0.0001; at the upper 95% limit of that rate, 0.04.

- **One encounter or more qualifies:** codas are there. We report their number, gaps and elevations, and the finder's miss rate beside them.
- **None qualifies, some clips marked:** not shown. We list the clips as leads.
- **No clip marked:** none found. This does not mean silence; see the next section.
- **Review unusable:** if fewer than 80% of the planted clips are marked coda, or more than 5% of the rhythm failures are, no encounter qualifies.

**Smallest number seen in 80% of cases.** With 36% kept by the finder and 93% by the review, an encounter needs about 16 codas loud enough, whole and inside the chosen files. In busy recordings, where the finder keeps 13%, it needs about 45. Sixteen held-out encounters have ten files or more; the small ones cannot settle anything alone.

**Strongest rival.** Chance rows made by many foraging whales or dolphins at nearly the same elevation. The rhythm failures measure how easily the reviewer accepts them. A second rival, fast regular click trains, is why continuing rows and even runs that resume are not counted.

**What would refute a positive result:** the accepted clips turn out to be pieces of longer trains in the click tables 10 s before and after, or to have the pulse structure of another species. Both are checked for every accepted clip and reported.

## Limits to state with the result

- **Callers.** Two whales at one elevation look like one. We say "at least two" only if two accepted codas overlap in time and differ by more than 0.5 ms in delay without being copies. We never count callers beyond that.
- **Known rhythms only.** Rule 2 finds what resembles published Pacific codas. A new local type could be missed, and three-click codas and gaps over 0.45 s are not searched. The mix of rhythms we report is the finder's mix, not the whales'.
- **Planted codas are easy.** They repeat one waveform exactly, and only files with a loud clean click could supply one.
- **Reviewer.** The same AI agent built the finder and marks the clips. The key is hidden, the taste is not independent.
- **Files.** They were chosen for clicks. Whales that socialise without clicking may be missed.
- No meaning, clan, identity or reply is claimed.

## Commands

`DATA` holds S02.csv. Python with numpy 2.3.5, scipy 1.16.3 and matplotlib, and the `flac` command.

```sh
python3 -s -E experiments/california_codas.py DATA --test
python3 -s -E experiments/california_codas.py DATA --search held-out --procs 6
python3 -s -E experiments/california_review.py DATA held-out          # sheets; then write marks.csv
python3 -s -E experiments/california_review.py DATA held-out --score
python3 -s -E experiments/california_clans.py DATA/S02.csv            # why no clan is named
```
