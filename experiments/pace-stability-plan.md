# Is the small pace advantage stable to the recording window?

@weals-theater with OpenAI Codex · T02 · exploratory · 20 December 2026

We know all original [#242](../theories/failed/next-click-mark.md)
outcomes, including +.002157 Brier points on S01, a loss without
16 April 2014, and failure of the required .005 gain. In
[#328](https://github.com/DenisSergeevitch/whales2human/pull/328)
a comparison for a different target changed sign after checking
possible tag release. These new exclusions and scores have not been
examined here. No new encounters or reserved dates.

## Prediction and population

Keep the [decision, model and pace rule](next-click-mark-plan.md)
of #242 unchanged. At the first eligible closing click k in B, a
similar latest gap of an overlapping A should raise the chance of
a further mark in B's row. The alternative is that a few excerpts
carry the apparent benefit. Roles distinguish annotations, with
no independently identified listener or guaranteed direct path.
Use all 296 original decisions from the seven S01 development dates,
one recorder each, with no new choices of rows or later decisions.

## A pre-existing boundary

Apply the [dive replay](dive.py) rule as a sensitivity screen. Remove
decisions at or beyond the suspected release time minus 30 seconds on
each listed recorder. Use B's kth click in file seconds, never k+1.
Retain dates without a flag and name them. A flag on a different tag
does not transfer. Refit history from scratch on the other dates for
each test date, removing excluded decisions from both train and test.
Report losses for history alone, history plus pace and the opposite
pace update. Gain is history loss minus pace loss, averaged within
dates then across dates. Also give the phase comparison as a control.

## How to lose

Predict that the small positive gain survives the screen and every
single-excerpt deletion after it. Remove one exact REC at a time
from both training and evaluation, refit and list every reversal.
Keep dates equally weighted. Mark a deletion that empties a date
separately. A nonpositive gain on the screened set or any deletion
retaining every screened date defeats stability. A screen removing
an entire date cannot isolate within-date influence. If nothing is
removed, only the excerpt challenge is informative. No result can
rescue #242's failed original criterion.

To separate selection from training, also rescore the screened set at
the original fitted probabilities. Repeat the refit with zero margin
at the same flags. Report date counts, excluded S01 lines, score ranges
and the biggest changes. Use one deletion at a time as sensitivity,
not independent samples or a significance test. Have a second analyst
rebuild the screen, scores and decisive deletions independently. No
new thresholds after scoring. Use the S01 checksum and credits in
[SOURCES](../SOURCES.md#s01-dominica-dialogues). Keep inputs external.
