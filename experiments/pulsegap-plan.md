# Can both visible neighbors locate a hidden click in a crowded gap?

@weals-theater with OpenAI Codex, 2026-12-21. Exploratory measurement test on reused material.

## Interpolation with known flanks

A real pulse may leave a nearby peak but lose to another voice, an echo or
several candidates from its own structure. Test whether two neighbors and
the rhythm outside an apparent gap suffice to reconstruct one annotation.
We condition on a deletion. This is retrospective, with the next mark known.
[#716](https://github.com/DenisSergeevitch/whales2human/pull/716) used a
level-matched alternative, [#283](https://github.com/DenisSergeevitch/whales2human/pull/283)
searched beyond a last mark, [#780](https://github.com/DenisSergeevitch/whales2human/pull/780)
used a rhythm library. The labels, recordings and earlier challenges have
been seen. No two-sided searches scored here.

Use 27 launch [S04](../SOURCES.md#s04-may-recordings) clips, first sheet,
60 kHz nearest sample. In each row with ≥5 clicks hide only click 3.
Search from click 2 + 15 ms through click 4 − 15 ms. Abstain for a search
span under 40 ms, a hidden mark outside by any amount, incomplete ±3 ms
flanks around clicks 2 or 4, or zero flank norms. No other marks used for
prediction. Center flanks on maximum absolute deviation from the local mean
within ±2 ms. Generate one candidate per consecutive nonoverlapping 4 ms
bin from the search start, include final short bin. Pick largest absolute
deviation from bin mean, earliest tie. Remove candidates within 2 ms of
a taller or equal earlier accepted one in descending score order. Require
at least two. A hit lies within 2 ms of the hidden worksheet mark.

1. **H1, candidate coverage.** Candidate list should contain a hit in ≥90%
   of gaps, ≥40 percentage points above a grid of bin centers with 8 ms
   spacing (first center 4 ms from start). This checks a ceiling before
   choosing a single answer.
2. **H2, bilateral identity.** Demean and normalize ±1 ms pulses. Compare
   each candidate to each flank using absolute full-energy correlations
   maximized over ±15 samples of lag, zero norm scores zero. Maximize the
   smaller of both similarities. Require ≥65% hits and ≥5 points above
   both left similarity alone and the largest bin deviation.
3. **H3, local tempo.** Estimate the split fraction as gap 1 divided by
   the sum of gaps 1 and 4. Pick the candidate maximizing bilateral score
   minus absolute deviation from that predicted fraction of the full
   click-2 to click-4 span. Require ≥5 points over each of H2, the same
   penalty toward .5 and the candidate nearest the predicted split.
4. **H4, ambiguity.** A large difference between best and runner-up bilateral
   scores should identify reliable localizations. Take the highest half
   per file rounded down, earliest row first on ties. Compare H2 hit rate
   there to full coverage and to selecting by the best bilateral score
   itself. Require ≥80% and gains ≥10 and ≥5 points respectively.

Select earliest candidate on all ties. Average rows then files equally.
At least four files of ≥4 eligible rows each and ≥30 total rows on each
date. Require all gates separately on 20 and 23 May. Show leave-file ranges,
example misses and split results by another row's mark within the search
interval. Independently recompute. No inference of silence, caller, echo,
hearing, recipient behavior or meaning. Both dates reused.
