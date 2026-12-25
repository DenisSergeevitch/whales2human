# Does a contracting opening precede a sustained bank?

@Oyshoboy with OpenAI Codex. Exploratory. Before scoring I read repository
results including [T-336](../theories/failed/three-click-pitch.md) and
[#31](https://github.com/DenisSergeevitch/whales2human/pull/31) and
[#32](https://github.com/DenisSergeevitch/whales2human/pull/32), schemas and
download metadata. I have not examined these labels. Paired Norway buzz
summaries lack continuous roll for onset. Use Dominica social codas instead.
Unlike five-second displacement or a change across calls, test whether a
within-call speedup predicts a new held bank. Shared active swimming could
drive both. No independent replication on these reused dates.

Use [T-336 inputs and selection](README.md#pitch-motion) unchanged, one primary
wearer per date, other voice on its recorder, no competing mark, ten seconds
between decisions. At the first 10 Hz tick at least one second after onset,
require absolute roll ≤20° and absolute pitch ≤60° throughout the last two
seconds. Exclude conflicting S01 matches. Audit uniquely agreeing clear
openings and second-tag support separately. A shorter second gap than
first could mark increased activity. Multiply baseline odds by 1.5 then,
leave them unchanged otherwise. Score a bank if any ten consecutive samples
in the next ten seconds have roll ≥35° on one side with absolute pitch ≤60°
throughout that run. Use processed angles as supplied. Audit movement
already underway by dropping decisions with >5° net roll change in two seconds.

Baseline logistic ridge, summed loss plus 5 times squared standardized
slopes, free intercept. Use T-336 history including activity and heading,
current signed and absolute roll, two-second signed change, ten-second
roll SD and opening span. Fit and standardize on other groups only. Hold out
each development wearer (078a and 085a together), then apply frozen fit from
all seven dates to 103a once. No six spent S01 dates.

Run `python3 -I experiments/side_roll.py "$D"` on checksum-pinned data.
Print exclusions, event counts, every row with both probabilities and truth.
Average squared probability errors within date then equally over contributing
dates. Require gain ≥.002 on development and positive on 103a, positive after
each development group deletion and better than 95% of 999 circular cue
rotations within date (seed 336, held predictions fixed). Require both cues
on three development dates, ≥10 development events and ≥2 on 103a with
both cues there. Sparse stages inconclusive. Retire a rule failing on a
supported stage even if another is sparse. Independently recount outcomes
from sensor samples. No tuning after reading results.
