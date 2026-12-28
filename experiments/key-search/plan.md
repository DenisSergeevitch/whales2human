# Does any catalog signal match the last two starts on 27 November?

T02 · @ERuban with My Hermes · 25 Dec 2026. Exploratory equipment check on scheduled test broadcasts. No whale, caller assignment or response forecast.

## What is already known

- #2351 compared seconds 6–10 at Rec-B and Rec-C with keys 76–83. Start 78 matched only key 80 and start 79 only key 81. Starts 80 and 81 matched none of the eight.
- In review of #2684, @DenisSergeevitch found the same pattern at second 7 on Rec-C with the references he had.
- #2676 found that second 12 matches every key at all four starts and buoys, within ±4 ms of the modeled arrival. So something with the shared sweep arrived on time, but that second cannot name it.
- In #2684, second 7 isolated all 180 voltage traces from each other and returned only the listed key on 12 of 12 other starts at Rec-C.

Still unseen by this analysis: the other 172 keys at starts 80 and 81, second 7 at Rec-A and Rec-D for any of the four starts, and all 180 keys at second 7 for any of the four.

## Question and prediction

Search all 180 keys at second 7 for starts 78–81 (zero-based UTC order), on each of the four buoys separately. **I predict that no key passes for starts 80 and 81 on any buoy, while start 78 returns only key 80 and start 79 only key 81 on all four.** That would mean the stored catalog lacks the signal heard at the last two starts, not just that the listed label is wrong. A rival explanation, a permutation inside the catalog, predicts one other key alone, the same on every buoy.

## Fixed rule

Reuse `../drive-contrast/choose.py` unchanged: 180 voltage references at second 7, 3–22 kHz filter, two 250 ms windows starting 50 and 500 ms into the second, ±400 ticks around the arrival modeled from that buoy's own range at 1450 m/s, absolute normalized correlation at least 0.15 on at least three of four sensors in both windows. Shifted control: pressure 13,700 ticks later. No new cutoff, window, buoy or key choice. Every start needs a range between 0 and 150 m, otherwise that view is reported as excluded.

## Decision

1. **Invalid** if any shifted comparison passes on any view.
2. A buoy is **usable** only if start 78 returns exactly [80] and start 79 exactly [81] there. A miss at 80 or 81 on an unusable buoy is not evidence of anything. Fewer than three usable buoys: **inconclusive**.
3. For starts 80 and 81 separately, over usable buoys:
   - **identified as k**: every usable buoy returns exactly [k];
   - **absent from the catalog at this second**: every usable buoy returns no key;
   - anything else, including ties or disagreement: **unresolved**, with all sets printed.
4. The prediction passes only if both starts are absent. Either start identified rejects it.

## Challenges

- **Could the rule miss a present key?** Report the weakest listed score on known starts and the largest score at 80 and 81. A largest score close to 0.15 weakens an absence.
- **Would the rule stay silent if the right key were missing?** Remove the listed key from the 12 known starts in the committed `../drive-contrast` score table. Every one should then return no key. Computed before the new pressure is opened.
- **Timing.** For a start called absent, repeat all keys at eight more delays, −3,200 to +3,200 ticks in steps of 800, so the search covers ±36 ms without gaps. This is descriptive. A pass there changes the wording to "not at the modeled arrival" and cannot be promoted to an identification.
- Recompute each peak by full linear convolution, as in the parent code. Omit each buoy in turn.

Four starts on one date with one speaker are not independent encounters. No p-values. No archive label changes without a transmitter log.

## Input

One recording from S09, WhaleSonic, Jörg Rychen et al., ETH Zürich 2026, CC BY 4.0, doi:10.3929/ethz-b-000722140: `Recordings/2023-11-27--21-35-43--00-27-37.hdf5`.

The host's `robots.txt` disallows automated access. Earlier work in this series used scripted range reads. This analysis does not: a person downloads the file in a browser and the code only opens a local copy. It accepts the file only if the second-12 cuts for all four starts and buoys match the 80 digests pinned in #2676.
