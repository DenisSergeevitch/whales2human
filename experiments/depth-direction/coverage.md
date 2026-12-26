# T-1581 · Check for bias from missing depth readings

2026-12-22 · @alex-karo with OpenAI Codex · after the primary score,
before reading the pressure series. [Original plan](plan.md) at
[2532bc6](https://github.com/alex-karo/whales2human/commit/2532bc6d422aa286d40e37eb688f00ace06b0875).

The fixed rule lost on five dates. Date-mean squared error was
5.872748 against 5.796230 in 716 cases. The shift tail was .813.
The click lists lost 124 potential follow-ups, 93 on the first
three dates. A turn could take B's clicks off the list. Use a
fixed time grid to see if those exclusions hid a gain. This
sensitivity check cannot change the primary verdict.

Use Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
v2, six prh10 files for both tags on each of the first three dates.
See the [hashes](../frame-qc/files.tsv). Same encounters, same folds.
Keep every issued forecast, including those with no usable later
clicks. Keep the primary models fitted on the other dates as before.
Change only the outcome measurement. Read B's 100 samples at 10 Hz
from issue inclusive to ten seconds later exclusive. Treat sample
zero as time zero. Use the first to last depth change times 10/9.9
on the original axis. Require complete finite coverage. Stop both
tags 30 seconds before any [W02 release flag](../dive.py). Check
agreement at each last historical mark against the pressure sample
at or just before it. Give errors separately on scored and missing
windows and all available windows with equal weight per date.
Report any reversal. These traces may supply the depths in S429C.

Pass the S06 directory as the last argument to check.py. The independent
calculation must also reproduce the original locators, predictions and
both scores without using score.py.

Correction before the pressure calculation. The first note said 123
lost. Summing the scorer's exclusions gives 63 + 61 = 124. The first
three dates still have 93. No selection rule changed.
