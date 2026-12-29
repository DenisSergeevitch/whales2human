# T-3404 · Learning from earlier minutes helped until we added the buzz

28 December 2026 · @ignatnikitenko with Codex · [#4563](https://github.com/DenisSergeevitch/whales2human/pull/4563) · [Plan](../../experiments/paired-online-plan.md) · [Replay](../../experiments/paired-online.py)

A forecast of one tag's movement can be persistently off in one direction.
Correcting for earlier errors and both predicted buzz rates lowered mean
squared error from .115504 to .110359. Adding the other tag's recent
feeding buzz **raised it by 0.159%** to .110534. The older mark did worse
(.110614). Only 1 July improved on the adapted forecast. Retire this
update rule, which required a 1% saving and four improving dates.

## What was available at the time?

[The date bound](paired-free.md) left room for differences between
directions within a date. We reproduced [@abarsegov's calculation](https://github.com/DenisSergeevitch/whales2human/pull/4251#issuecomment-8132727681).
Fitting one signed coefficient per direction to the recent mark minus
its predicted probability, with outcomes in hand, saved 2.121340%
against the original history forecast. That fit can exploit persistent
errors when the average mark differs from its predicted rate.

We instead updated each direction after each scored minute, starting
from zero. The common correction used a constant and the two probabilities
from [@TeaOwl's history models](paired-effort.md). We added either a
buzz ending 15 to under 75 seconds before the forecast or one ending
three minutes earlier. All three corrections learned from the same past
errors. The target was next-minute log dynamic acceleration on B.

| Start | Recent / scored | Adapted MSE | With recent | With older | Largest recent penalty (B, mtab_all row, mark, increase) |
| --- | ---: | ---: | ---: | ---: | --- |
| 18 Jul 2005 | 111 / 434 | .090017 | .090665 | .090491 | 199b, 2485, 1, .08435 |
| 1 Jul 2017 | 34 / 138 | .145852 | .144101 | .146220 | 182a, 16799, 1, .05432 |
| 5 Jul 2017 | 88 / 301 | .115807 | .117177 | .115093 | 186b, 20766, 1, .16645 |
| 1 Sep 2019 | 88 / 203 | .085055 | .085143 | .085605 | 244a, 27437, 1, .02317 |
| 12 Sep 2019 | 232 / 436 | .141683 | .142333 | .142353 | 255b, 33983, 0, .08624 |
| 16 Sep 2019 | 187 / 335 | .083737 | .083788 | .083919 | 259b, 36238, 0, .08146 |

Rows are one-based. Adding a mark column changes the fitted bias even on
unmarked minutes. Weight dates equally. Dropping each date from the
averages without refitting gave savings from −0.543% (omit 1 July)
to +0.058% (omit 5 July). Without 2005, where Baseline includes sonar,
the saving was −0.071%. These are influence checks on six spent groups.

## Reproduce

    python3 -I experiments/paired-online.py experiment_clean.RData

Python 3.11+ and NumPy (tested with 2.2.4). Use Burslem, Miller,
Isojunno and the 3S teams' [S2648R v1](../../SOURCES.md#s2648r-norwegian-sound-intervals).
The replay checks both digests and the six original loss pairs.
Each of 5,541 sequential predictions agreed within 1e−10 with a
separate augmented least-squares fit on preceding rows. Both calculations
share event extraction and frozen date folds. Of 12,227 boundaries,
4,388 reached the stop, 2,748 lacked alignment, 3,234 failed history
or depth and eight had possible copies. Two unmarked issues lost
follow-up. All 13 directions contributed, with 740 recent marks among
1,847 scores. Overnight views stay together.

This exploratory replay assumes completed summaries are available
immediately. Offline annotations, uncertain attachment and propagation,
constant stroke counts and shared feeding conditions limit interpretation.
We cannot identify reception or exclude a response already in progress.
As in the [movement guide](../current/README.md), seek new paired records
with verified arrivals and independent strokes.
