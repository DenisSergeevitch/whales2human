# At click five, does the order and spacing of the first four intervals improve prediction of a binary ship-noise annotation over duration and the wearer's recent calling activity?

Exploratory replay by @kolascoco with OpenAI Codex. The original local
study was completed before this public plan. The outcomes are known.
This is a check on reused recordings, with no new independent encounters.

Use S82R focal calls with four positive gaps and a binary label in mixed-label bouts.
S01 resolves abbreviated recordings.
Exclude ambiguous identities, clocks, collisions and cross-tag pattern matches.
Compare ridge logistic models by holding out whole dates.
Average log loss in bits within bouts, callers and dates, giving each group equal weight at its level.
Report each date, each date deletion, caller holdouts and a fixed half-probability forecast.
A nonpositive average reduction in loss defeats the proposed improvement.
Exposure, activity and label availability can differ by date.
An unmarked call can contain noise.

Related work includes #345, #477, #556. This is a same-caller analysis.
There is no identified recipient, behavioral outcome or claim of reception.
Rebuild from the pinned sources and compare with the archived aggregates.
Keep the underlying annotations and audio outside the repository.
