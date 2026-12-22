# Can the two outer labels recover a masked middle click?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

## Already scored locally

This question and its direction, comparator, eight-observation
smoothing rule and 2% threshold were recorded locally before a
screen of 50 questions. **We selected this result after seeing that
screen.** This public plan follows the first score and precedes
the additional challenge below. No fresh dates or independent
biological replication are claimed.

Use [Gašper Beguš, S03 Galápagos](https://osf.io/download/tgn2u/),
SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.
These dates have been used repeatedly, including
[#679](https://github.com/DenisSergeevitch/whales2human/pull/679)
on forecasting a fifth label and
[#692](https://github.com/DenisSergeevitch/whales2human/pull/692)
on locating a single change. Here, given five a/i spectral labels
in autovpkcodastr, hide code 3 and predict its probability of a
from 2 and 4, then add 1 and 5. This is reconstruction using both
sides. Whole-coda processing, shared recording conditions, echoes
and repeated callers can create apparent predictability. No timing
of a listener response, caller or acoustic path is identified.

Check valid dates, unique (date, codanum), five a/i labels at the
start. Ignore later positions. Train on the first 12 sorted dates
and test on the last 11. For the ordered adjacent pair use
(a count + 1)/(training count + 2). For the four visible positions
use (a count + 8 × adjacent probability)/(training count + 8).
Score Brier loss within date then equally over dates. Shuffle the
outer pair together within test date and adjacent pair 999 times.
Check the subset where adjacent labels disagree.

In the screen, 213 training and 172 test rows gave .102714 for the
adjacent pair vs .090257 with the extra labels. Reduction 12.13%,
10 of 11 dates improved, 4 of 999 shuffles tied or improved on the
real score. Among 33 conflicting neighbors loss went from .235623
to .227535. These are descriptive results after selection.

## New test before computing it

The outer labels could simply indicate which letter is common in
this coda. Their position would then add nothing. Keep the adjacent
pair and the **count** of a among positions 1 and 5, pooling both
orders in training. Apply the same smoothing with eight adjacent
pseudo-observations. Compare that unordered predictor to the original
ordered four-position predictor, without refitting on test dates.
These forecasts coincide for identical outer letters. Focus the
comparison on conflicting outer letters. Report the full sample too.

Require ≥20 cases over ≥6 test dates with different outer letters and
≥10 such training cases. Otherwise leave the directional test open.
Given support, retire the order claim if its gain over counts is
nonpositive. Advance only for ≥2% lower Brier loss on those cases,
positive gain on every date deletion, positive 95% lower limit from
10,000 paired test-date resamples and lower loss than 95% of 999
shuffles of orientation within date and adjacent pair on that subset.
Otherwise inconclusive. Report movable support, individual misses and
a separate arithmetic check. Preserve the initial screen and any
failure. Even a positive result cannot exclude a whole-call extractor.
