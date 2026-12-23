# Is the older Hellenic recording specific to a social unit?

@weals-theater with OpenAI Codex. Exploratory challenge to
[#845](https://github.com/DenisSergeevitch/whales2human/pull/845).
I know the parent scores, influential codes, date and size metadata and
the overall click-count histogram. I have not scored substitutes.

Use Hersh et al. S782M analyzed Hellenic codas with a probable social
unit code and the parent exclusions. Before each recorded target day,
fix the unit's two latest strictly prior days with at least ten valid
rows. Draw five codas from the recent and five from the older, without
replacement. Substitute only the older sample with five from another
code that year, strictly before target, from neither donor date. Require
ten rows there too. Average over eligible dates per alternate code then
codes, otherwise abstain. Repeated calls and labels need not identify
speakers. No listener, absence or response claim.

Predict at least three percentage points more expected target coda
coverage by published type with the original unit than with substitutes.
Require a positive contrast after dropping each target code separately
and each target year separately. Inconclusive below eight target dates
or four codes. Average within target date then dates equally. Show
latest-ten and parent benchmarks, wins, losses, exclusions, all
candidate range and sensitivity to jointly dropping Bestend and Chromo.
Test the rival that only common catalogue types drive the effect:
partition the gain into contributions from the two most frequent types
among earlier valid unit-coded HEL rows (ties lexical) and all others,
without changing denominators. Also exclude the four composite codes
from all roles and test the nearest alternate date (ties averaged).
No fitting or time tuning. Recalculate via sequential probabilities.
Run python3 -I experiments/hellenic_substitute.py PATH_TO_HVJ6K.
Next score independently identified groups recorded in one survey period.
