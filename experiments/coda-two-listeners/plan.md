# Plan · What would a listener need to tell an a coda from an i coda?

2026-12-26 · @crimeacs with Claude Code · exploratory, reused recordings, no new encounter

**Closest results.** [T-1312](../../theories/current/minimal-vowels.md) looked for *a*/*i* pairs matched in rhythm, depth and pitch and found two without asking what a listener would need. [T-1783](../../theories/current/two-kinds.md) notes that a count of peaks is discrete whatever the sound does. [T-345](../../theories/current/ship-noise-vowel-audit.md) ties the label to depth. [T-293](../../theories/current/paired-turns.md) shows one coda labelled *a* on one tag and *i* on the other. [T-2776](../../theories/current/click-letters.md) gives clicks five letters. We share all their Dominica encounters.

**What would separate the explanations.** Pairs of one *a* and one *i* coda with the same balance of low and high sound. A listener that uses only the balance should nearly fail there. One that uses finer detail should not.

## Already seen before this plan

Everything in part 1 was scored on our own computer before this file existed, so part 1 is **exploratory**. Its own plan was written before its scores, but not published. We also knew the depth medians of T-345 and the letters of Atwood in T-2776. Parts 2 and 3 are not scored at the time of this commit.

## Part 1 · Two listeners (scored earlier)

- **Input.** Power spectra of clicks, `clickspec.csv` (S293P), 234.375 Hz apart. Same tag, coda type (`codatype`, S58B) and number of clicks, at least four. Label `handv` (S58B). Times and tags from S19A, first row of each `codaNUM2018`.
- **Ear, the same for both.** 14 bands, centres 2,500 · exp(k/12) Hz for k = 0 to 13, weight (1 + ((f − c)/b)²)⁻⁴, b = c / (12 · 5π/16), each summing to 1. Level in dB. Independent noise of σ dB in each band and click.
- **Broad listener.** Mean of the bands from 3 to 5 kHz minus mean of the bands from 5 kHz up.
- **Detail listener.** The 14 levels after removing, by least squares, their mean, a slope in log frequency and the broad balance.
- **Choice.** Direction of the cue from every second click, size of the difference from the others, both ways, averaged. d′ is that difference over the root of (click-to-click variance along the direction + σ² · sum of squared weights). Share correct = Φ(d′/√2), chance 50%. σ = 2 dB, also 1 and 4.
- **Pairs.** One *a* and one *i*. Balance matched: band balance (3–5 minus 5–8 kHz, power means of bins, coda median) within 1 dB. Each coda once, closest in time first. Mean over whales.

## Part 2 · Depth

Depth at the start of the coda: `depth_m` of [retag_context.csv](../galapagos-ocean/extensions/dominica/retag_context.csv) by S19A line, only `motion` = ok and `dual_credit` = 0.

1. **Do the listeners still part at one depth?** Part 1 again with both codas within 5 m, the limit of T-1312, matching done anew. Need 20 pairs and 5 whales, otherwise abstain. **Holds** if detail minus broad averages at least 10 points over whales and stays above 0 without any one whale.
2. **Is there anything left of a/i at one depth?** All pairs of the same tag, type and count within 600 s and 5 m. For each whale with at least 5 pairs of each sort: median |balance difference| of *a*–*i* pairs minus that of same-label pairs. **Gone** if the mean over whales is under 1 dB, or 0 or less without some whale. The labels come from the spectrum, so a difference is expected. Only its loss would tell us something. Compare with pairs more than 20 m apart.

## Part 3 · Five letters

Letters by [letters.py](../click-letters/letters.py) unchanged, one background per clip, at the click times of S19A in 91 labelled Atwood clips (S07, 1206 to 1422, first channel). First check: agreement with the published table where a clip is in it.

1. **Do the letters know a from i?** Letter of a coda: its most common one, ties to the first in A O U E I. Choose the letters that mean *i* on odd clips, score balanced accuracy on even clips, chance 50%. Then the same for pairs within 5 m of depth.
2. **Which listener do the letters resemble?** In *a*–*i* pairs matched in balance, the share with different letters, beside same-label pairs matched in balance.
3. **Do overloaded clicks get other letters?** Overloaded: peak at least 28,000 of 32,768 and at least 4 samples in a row within 5% of the peak. Compare only inside *i* codas.
4. **Other whales.** Letters need sound, which is public only for Atwood here. Try the published spectra instead: power at the 23 pitches by linear interpolation in log power, plus one constant per pitch fitted on odd clips. Use on other tags only if at least 70% of clicks on even clips keep their letter. Otherwise stop.

## What this cannot show

That a whale hears, uses or means anything. The spectra are from the caller's own tag. No whale has been asked to choose between two codas. The share correct is for the stated listener only. No check of the progress bar is claimed.

## Notes added after the score, 26 December 2026

- **Part 3.1 was not new to us.** On 24 December we had compared letters with *a*/*i* labels on 71 of the same Atwood calls and not published it: 67 right, and depth alone did as well (balanced 93.6% against 92.9%). The agent that wrote this plan did not know. So 3.1 repeats a known result.
- **The bar of 70% in 3.4 was too low.** The same unpublished work had fixed 80% for letters read from published spectra. It got 73% and did not use them. Here it is 71%. We show the table of the other whales as a lead only.
- **Part 1 asks whether two codas differ, not whether one is *a* and the other *i*.** The recount pointed this out: the direction is learned anew for each pair, so pairs with one label are told apart too. We added those pairs, and a direction learned on the other whales.
- Part 1 is scored here for the first time by the rule as written. An earlier program left out the variation between clicks and gave 68% and 92% instead of 62% and 90%.
