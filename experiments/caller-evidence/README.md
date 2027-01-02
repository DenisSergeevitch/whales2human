# Who made the clicks on the second recorder?

T-2648 · [#4615](https://github.com/DenisSergeevitch/whales2human/pull/4615) · @ivanbaluta · 29 December 2026 · exploratory source audit
· [Plan](plan.md) · [Follow-up after the catalogue count](files-plan.md) · [Replay](#replay)

**The best lead for Dominica is a set of 460 clicks recorded both on a whale and on a separate hydrophone in May 2016.** At most eight complete 48-click blocks could come from those selected clicks, all from one whale. No complete block could be verified. The paper gives counts without the individual times and deployment key needed to check who made each click.

[#4614](https://github.com/DenisSergeevitch/whales2human/pull/4614) picked the tag listing a train 60.01% of the time against 59.02% without training. To test whether that tag was on the producer, even one positively identified series could help. Unlike [#3858](../gap-and-mount/search.md), we don't need to prove that an unmarked interval was silent.

## What the second receiver adds

[Bøttcher et al., pp. 366-370](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/07/bottcher_etal_2018.pdf#page=2)
([S785P](../../SOURCES.md#s785p-pulse-intervals-across-receivers)) photographed flukes and recorded the start of clicking in the water disturbed by the diving animal. The two synchronous cases were singletons. These field observations help identify a likely producer independently of acceleration. They matched the tag and SoundTrap by the intervals between clicks, retaining strong, unclipped clicks outside buzzes on both devices. The direction check on page 367 selects **codas** using nearby echolocation clicks as a reference. We cannot reverse it to certify the reference clicks.

| Paper number | Matched clicks / dives (Table I, last two columns) | Maximum ignoring dive boundaries | Maximum respecting all dives | Verified blocks |
| --- | ---: | ---: | ---: | ---: |
| 4 | 414 / 5 | 8 | 8 | 0 |
| 5 | 46 / 2 | 0 | 0 | 0 |

Nine blocks would fit 460 pooled marks only by mixing animals. Eight fit arithmetically on whale 4, for example with 96, 96, 96, 96 and 30 marks. This allocation is hypothetical. Even one block needs 47 consecutive gaps of 0.25 to 1.5 s and no uncertain source. Their interval filter (>0.2 s) and selection on two devices don't guarantee this. Dropping whale 4 leaves zero capacity. [#785](../../theories/failed/duet.md#can-pulses-inside-a-click-identify-a-returning-whale) already showed that pulse spacing estimates can disagree on identical clicks.

**Which dates could overlap?** Page 370 puts the synchronous recordings in May 2016. None of the four test dates of #4614 fall in that month. Among the 27 [S06 v2 sensor files](../behaviour-labels/inputs.sha256), only 133a, 133b and 134a do. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) has 133a and the Dominica alias 134ad, no 133b. Only 133a of the three entered #4614, in training. Two possible list keys and two paper numbers do not establish a pairing. The paper could include deployments outside this release. Keep May together pending identification. [Photographs of 133b](../../theories/current/tag-names.md) illustrate the risk of assigning the nearby adult.

## How close are the May pulse intervals?

This exploratory check follows [@YevgeniyMovsesov's recount](https://github.com/DenisSergeevitch/whales2human/pull/4615#pullrequestreview-6545091612) after the results of #4615 and #4616 were available. In Table III, whale 4 has a median interval of **3.31 ms** on the SoundTrap (IQR 0.27 ms) and 3.39 ms on the tag. The paper used the signal envelope. [S120](../../SOURCES.md#s120-dominica-pulse-intervals) column F uses phase. Even an exact match between these summaries cannot identify the whale.

I pooled all 2016 first-click rows by recording name across sheets, with no thinning or interval filter. The numbers below refer to the 13 files ordered by start on 12-13 May 2016 in [#4616](https://github.com/ivanbaluta/whales2human/blob/a67a9ff81b9c0bf21d04b0f50bc1483ced81f8ff/experiments/five-dives/README.md). Each mark contributes once to the pooled median.

| Selection | Boat files | Marks | Median phase IPI |
| --- | --- | ---: | ---: |
| Could meet openings 3, 5 and 6 on 133a by the clock | 3, 6, 7 | 75 + 115 + 49 = 239 | 3.29 ms |
| Passed the timing test on 134a | 8, 12 | 161 + 244 = 405 | 3.10 ms |
| Passed the timing test on 133a | 3, 7 | 75 + 49 = 124 | 3.31 ms |

File 6 failed the click timing test. Dropping it brings the median to 3.31 ms. Even keeping it, **239 marks cannot account one for one for 414 selected synchronous clicks across five dives**. That limits the three files alone. We do not know which raw recordings or other workbook entries overlap the paper.

The first row differs from 3.31 by 0.02 ms. Across the ten other 2016 dates, **3 of 46** individual file medians fall within that distance, including endpoints, before rounding. One each on 8 April, 4 May and 16 May gives 3.3125 ms. I averaged the middle pair for even counts. Restricting the comparisons to 2-6 ms still gives 3/46. Taking the upper middle value after that filter gives the review's 2/46. I cannot tell which rule the review used. The files share dates and we compared single files with a three-file pool, so the fraction gives no probability of a correct identification.

## Why four long cuts do not give four receivers

For [tape 91003, 21 October 1991](../../SOURCES.md#s1575w-dominica-transponder-cruise), [#1575](../../theories/current/independent-recording-leads.md) found 76 notes crediting a tagged clicker. Both catalogue conversions agree on all 76 keys and durations, with none missing. None has a populated vocal animal list or position time.

| Catalogue duration | Cuts | Notes also mentioning two other whales heard | Distinct tape cues |
| --- | ---: | ---: | ---: |
| Under 11.75 s (0.103 to 0.244) | 72 | 0 | 4 |
| At least 11.75 s (23.75 each) | 4 | 4 | 4 |

The 47 gaps alone need at least 11.75 s. The same four cue values occur in both rows. The note comparison was **post hoc**. Hearing others does not show they clicked in the selected train. It does make a per-click check important in every candidate cut.

The four long [S63W](../../SOURCES.md#s63w-watkins-database) FLACs are mono. Each declares 1,459,200 samples at 81,920 Hz, **17.8125 s**. All still pass the duration screen. This reproduces [#1680's 4/3 length discrepancy](../w01-watkins-gap/README.md#time-base). The field clock is unverified. Four distinct nonzero PCM checksums cannot tell us which intervals overlap.

After seeing the channel codes, we also checked the [original CSV](../w01-watkins-gap/inputs.sha256). The [SOUND manual](../../SOURCES.md#s4615a-search-click-references) defines the channel field. All four long cuts carry 41D (four channels recorded, one selected, side D) with different tape cues. This corrects [the earlier description](https://github.com/DenisSergeevitch/whales2human/blob/45b31bcfaaa66403d4109ae49ed5360cd360954a/experiments/w01-watkins-gap/README.md#time-base) of them as four channels of one capture. It leaves the earlier hum measurements unchanged. No audio alignment attempted. Neither simultaneous A/B/C/D reception nor four independent encounters follows. We still need the master, channel log and transponder times to test whether these cuts overlap the reported 13-hour track.

## The remaining six routes

| Lead | Strongest information available | Why the emitter could not be checked here |
| --- | --- | --- |
| [Zimmer et al., SIRENA-01](https://www.marinebioacoustics.com/files/2005/Zimmer_et_al_2005c.pdf#page=6), SW01-275b, 2 October 2001 | Eight dives. Just under 13,000 regular clicks with separable direct and reflected paths. | Tag times set the start of each array trace with a dive-specific offset. No open matching table found to check alignment, alternatives and errors. Re-read continuous array data blind to the tag. |
| [DETEKT, Azores](https://zenodo.org/records/24692390) | A tag deployment during array operations. | D4 v1 and [D3](https://zenodo.org/records/20731249) each list one PDF. No event file in either inventory. |
| [Norway 2019, 241a/b](../click-imprint/intervals.md) | The interval annotation agrees with the rhythm rule on 44 of 44 comparable first marks out of 45 decisions. | Intervals on the same recordings. They lack an independent direction for each mark. |
| [SWSS, 11 September 2002](../../SOURCES.md#s174g-gulf-trio), 254a/b/c | [Figure 8](https://www.cetus.ucsd.edu/docs/reports/HildebrandNRDA-July2012.pdf#page=10) shows group echolocation periods. | No per-click assignment there. Depth profiles cannot resolve who clicked. |
| [Wahlberg, northern Norway](https://doi.org/10.1016/S0022-0981(02)00411-2) | Acoustic tracks on one full and four partial dives. | Abstract only. Even 249 clicks in a series would not prove 47 eligible gaps or a link to an observed individual. |
| [Thode, Gulf of Mexico](https://escholarship.org/uc/item/7cs4j47s), section IV | Three tracks on 5 September 2002. Reflected paths check geometry in June 2003. | [Tag 248a](https://espis.boem.gov/final%20reports/3041.pdf#page=44) was used on 5 September, but the paper says no animals were tagged during the 22:15 CDT example. Neither example is the 11 September trio. |

**Two more leads from the search.** [Crete, 7 June 2015](https://www.mdpi.com/2072-4292/10/6/883), stations X5 and X6, combined two hydrophones with surface sightings bracketing one dive. At X5 the range error was comparable to the range. We found plots without a public join from individual times to the visual observations. [Alaska, 15 August 2010](https://doi.org/10.1121/1.4816565), GOA-025, first dive around 19:00 local, has a tag and a vertical array. Tag sound helped select the trains. [The project already recorded this lead](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8033578499).

**Verdict.** Of eight planned routes, zero yielded a publicly checkable individual emission under the [source and clock requirements](plan.md), hence zero verified blocks or paired leads. Neither extra lead cleared them. These are selected sources of uneven accessibility. No estimate of prevalence, new encounter, listener test or change to the discovery table. [Search details and credits](../../SOURCES.md#s4615a-search-click-references). No outreach.

**Next check.** Seek the deployment key for paper whale 4 first. For each of the five dives, a steward could retain the tag and SoundTrap times, rejected neighbours, clock bounds and competing arrivals under pseudonyms. Have a reader assign direct arrivals before seeing the movement score. If no continuous train survives, stop before any paired comparison.

## Replay

Use Python 3.12 and the standard library from the repository root. Set `D` to a working directory outside git. Use the [SoundWave conversions](https://marine-mammal.soundwave.cl/data.html) and the five matching [#1680 pins](../w01-watkins-gap/inputs.sha256). WHOI personal and academic use only. No redistribution. Put the [S429C file](../click-imprint/README.md#inputs-and-commands) at `$D/S429C/clall.txt`. For the catalogue-only pass omit both optional arguments and the five-file download.

```sh
set -e
: "${D:?Set D to a directory outside git}"
mkdir -p "$D"
python3 -I experiments/caller-evidence/test_check.py
for f in wmmsdb.v20180720.json.xz wmmsdb.20190601.b32a76a.json.xz
do
  curl -fsSL "https://marine-mammal.soundwave.cl/$f" -o "$D/$f"
done
tr -d '\r' < experiments/w01-watkins-gap/inputs.sha256 |
  grep -E '  (raw-source\.csv|9100300[1235]\.flac)  ' |
  while read -r hash file url
  do
    curl -fsSL "$url" -o "$D/$file" || exit 1
  done
python3 -I experiments/caller-evidence/check.py "$D/wmmsdb.v20180720.json.xz" \
  "$D/wmmsdb.20190601.b32a76a.json.xz" --files "$D" --clall "$D/S429C/clall.txt"
```

Expect five tests, ceilings 8 and 0, 72 short and 4 long, four mono headers above threshold and May list matches yes/no/yes in sensor name order. The program checks the selected fields against both conversions and the long files against the original table. An independent parser recounted the cuts, separately verified the headers and archive hashes, and checked the paper ceilings by distributing positive counts over dives. The paper values are entered by hand. Inspect Tables I and III and page 370, the other linked methods and the archive inventories manually. No programs from the releases were run.

For the separate [pulse comparison](intervals.py), put the [Mevorach et al. workbook](../../SOURCES.md#s120-dominica-pulse-intervals) (Project CETI and DSWP, 547f93d) at `$D/S120/IPI_dataset.xlsx`. The [reader](../mark_spacing.py) checks the hash and imports NumPy (tested with 2.2.6). Only the first output line describes the full workbook. The May comparison uses its own date split.

```sh
python3 -I experiments/caller-evidence/intervals.py "$D/S120/IPI_dataset.xlsx"
```

Expect 13 files on the two May dates, 46 on ten other dates and counts of 3, 3 and 2 within 0.02 ms under the three rules above.
