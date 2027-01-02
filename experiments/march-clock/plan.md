# Can other events put boat file 18 on the tag clock?

T-2648 · @ivanbaluta · 29 December 2026 · exploratory clock audit

## Why this file?

On 26 March 2015 [#4620](https://github.com/ivanbaluta/whales2human/blob/4d1496a4b9132f3d2e37e0ae836b788e5f170796/experiments/boat-2015/README.md) found 191/191 hits on sw15_085a including 87 adjacent marks. It rejected file 18 because the predicted first arrival was 166.808 s late (limit 120 s). Moving all origins 150 s earlier admitted it. We know that result, the candidate, the [photo assignments](../photo-names/output.txt) and the previously reported clocks. We have not scored the remaining file starts or refitted this clock without the event.

Are two camera readings enough to explain the failure, or are we choosing one because the fit is good? [T-2023](../dive-order/two-cameras.txt) extrapolated 156 s between the cameras from pairs of fluke photos through 9 March. [T-2858](../tag-names/second.txt) uses 155 s on 26 March and gives its origins on the camera that reads **ahead**. Its [main estimate](../tag-names/names.txt) for 085a is 08:52:29 using all three photographed dives, including the event under test. None of this establishes which clock best represents the recorder.

The distinguishing evidence would be agreement on the recorder convention from **other** launches before using file 18's clicks. Test the two discrete readings only. No search over recorder offsets, calibration on target marks or choice by fit. This is an offline audit of a shared timing pattern, with no receiver, behavior forecast or progress claim. One reused day including every tag, file type and annotation. Omitting it leaves no sample.

## Clocks without the target

Use Python 3.12, NumPy 2.2.6 and SciPy 1.15.3. Check the [matcher](https://github.com/ivanbaluta/whales2human/blob/4d1496a4b9132f3d2e37e0ae836b788e5f170796/experiments/five-dives/match.py) and [pressure reader](../photo-offsets/run.py) pins. Use LF for repository CSV checksums.

1. [S120](../../SOURCES.md#s120-dominica-pulse-intervals), Mevorach et al., Project CETI and DSWP, workbook 547f93d. Rebuild [the file numbers](https://github.com/ivanbaluta/whales2human/blob/6903f3d751f5e5160abc183ca305777fa8796510/experiments/boat-2015/plan.md) from all sheets, A 2015, B starts with 1, unique stripped D by parsed timestamp then name. Require 46 names and 17-20 on this date. Use file starts only, minus three hours per [T-2547](../photo-names/plan.md). Exclude systematic files because of [shared marks](../../theories/current/ipiclock.md). File 17 was short for an acoustic search but its filename still carries a time.
2. Hold out file 18 (D15_20150326_195219), its proposed pressure start 28923 s and **all** shots within 600 s inclusive of its corrected file start, on either side. This covers both camera readings and the 120 s uncertainty. Only the filename sets the exclusion. No arrival times enter either clock fit.
3. Use [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records), Konrad et al., and [the project reader](../dive-order/photographs.py). Take 26 March, positive integer IDN, DateTime rounded to seconds, uppercase Part in F, NNF, ESCF, FF, ESF, SLOWF, NN1F, NN2F, FFF, NNFFCF, F/D or "NNF FCF". Per ID keep the first unique shot and those >20 s after the previous unique shot. Group kept shots with consecutive gaps <=180 s as one episode, separately inside and outside the exclusion. Camera ID is unavailable. Keep ID 5151 fixed for the wearer as in [T-2858](../tag-names/names.txt) using [S19A](../../SOURCES.md#s19a-retagged-deployment). No TagOnTime or time-of-day correction from that table.
4. Rebuild openings by the [#4327 rule](../photo-offsets/plan.md) on Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture) sw15_085aprh10.mat, p and fs only, [fault and end repairs](../../tools/s06.py) and [S1821W](../../SOURCES.md#s1821w-wear-estimates) wear 0-34153 s (end excluded). For each second require at least six of ten samples in [-5,1300] m and take their median. Start a continuous run >5 m after a valid second <=5 m, reaching >=100 m. Require the proposed start present and remove it. Compare with [published dive bounds](../labels-use/dives.csv).
5. For each lag L = 155, 156 and 157 s (historical assumption, extrapolation and [observed separation](../dive-order/two-cameras.txt)), fit tag zero O on the ahead clock. Search 04:00-17:30 inclusive. Each remaining 5151 episode may match a remaining pressure dive d if a shot p or p+L falls within 5 s of O+d. Maximize ordered one-to-one matches. Keep all tied continuous intervals including endpoints via [clock_sets](../photo-offsets/run.py). Require at least two matches with total spread from earliest to latest solution <=10 s. Print alternatives including the one-camera fit L=0. Report the score and origin ranges after dropping each remaining pressure dive, without choosing a replacement clock from those fits.

## Which camera could the recorder follow?

If the corrected file start is f, its time on the ahead clock is either **f** or **f+L**. This shift has the opposite sign when applied to the tag origin. A camera gap alone cannot decide this question.

- Use the other three launches, including files with ambiguous identities. For every kept shot, consider both p and p+L. For 5151 use only readings consistent within 5 s with at least one non-target dive under **some** retained O. For other IDs allow both. Also show the comparison without the 5151 constraint. A file may fit both hypotheses, one or neither. Do not count the number of photos as votes.
- A launch fits if the file starts 20-80 s after any permitted lift, endpoints included. This is a working range from the [2016 observations](../photo-names/plan.md), not a measured 2015 delay. Repeat with 0-120 s. The [field method](https://doi.org/10.1038/s41598-025-23733-1) places the hydrophone at the dive site but does not calibrate file starts to the second. Keep all ID alternatives and show which launches have a compatible 5151 reading. Report any reuse of one episode by two files.
- Require at least two files that fit **only** the same convention from distinct episodes, at least one with a 5151 match, and no file exclusively favouring the opposite. This prevents a single launch choosing the clock. Show the choice dropping each file in turn. Require the same choice and adequate pressure fit across all three nonzero L and both launch ranges on the full comparison with 5151 constrained. The unconstrained comparison and deletions are diagnostic. If this fails, keep the original rejection and call the recorder relation unresolved. The trial cannot establish UTC or a drift rate.

## Reveal file 18

Check which camera readings can put a held-out 5151 episode within 5 s of O+28923. Show the implied launch delays for the two conventions. Report the last check even on abstention, without feeding any of it back into clock choice.

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques and the field teams, clall.txt via f35af43. Replay just the [published pairing](https://github.com/ivanbaluta/whales2human/blob/6903f3d751f5e5160abc183ca305777fa8796510/experiments/boat-2015/plan.md). Use finite nonnegative boat E through first +180 s inclusive and tag sss in [28923,29523). Sort unique seconds, round binary64 seconds times 1000 to ms (ties to even), keep the first then marks at least 150 ms after the last kept. Subtract first retained boat ms and dive start ms respectively. Scale boat times by 1+k/4000 for integer k from -16 through 16, round to 5 ms ticks (ties to even), shift 0-120000 ticks. Maximize hits within 30 ms inclusive, preferring smaller absolute k, smaller k then earlier shift. Also replay 15 ms and fixed k=0 at 30 ms. Require the original 191/191, k=-3, shift 46178 ticks and an 87-mark run on the original lists (consecutive hits on both, no intervening marks, both gaps 0.25-1.5 s inclusive). Stop on disagreement.

Report O + 28923 + fitted shift in seconds minus (f + recorder correction + first raw E) over every fitted origin for each reading. Compare with the original 08:52:29 and zero correction. Only call the link conditionally supported if the independent choice above passes and **all** its main errors have magnitude <=120 s and the held-out photo fits somewhere for every nonzero L. Otherwise distinguish a clock contradiction from a possible but unanchored link. Do not promote the run to a sensor test or identify a caller here. The next check needs an independent recorder timestamp if unresolved, a separate sensor test if supported.

Run `python3 -I experiments/march-clock/check.py "$D"`. Independently reconstruct the decisive matches and errors. No external data files in git, no external contact.

## 29 December 2026 - input check before fitting the two clocks

The exact-start prerequisite above failed. The pressure reader gives
28924 s, absent at 28923 s. The original analysis stops at that gate.
I inspected the pressure and table starts, the three 5151 photo episodes
and the four filename times. No new launch scores, clock fits or
acoustic replay used to choose this amendment. The earlier 191 hits
and failure of the clock were already known.

[The dive table](../labels-use/depths.py) uses
[zero-adjusted one-second means](../behaviour-labels/labels.py).
The pressure rule above takes medians without that zero adjustment.
Here are the seven starts in seconds.

| Source | Starts in order |
| --- | --- |
| Table, >=100 m | 2688, 10429, 17512, 22479, 25434, 28923, 31913 |
| Pressure | 2687, 10429, 17512, 22480, 25435, 28924, 31913 |

Separate exploratory diagnostic. Require the same seven starts in
order with a unique counterpart in both directions within the existing
five-second photo tolerance. Exclude the sixth dive in **both** lists.
Repeat all clock and launch comparisons above on each list separately.
For the withheld fluke and launch delay use the corresponding sixth
start (28923 or 28924). For acoustic errors keep **28923** with its
original search window and shift in both cases. Moving the acoustic
origin by a second while keeping the shift would move the same click
twice. Require agreement across both reconstructions for a conditional
diagnostic link. Neither version can undo the original stop.
