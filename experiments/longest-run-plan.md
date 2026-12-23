# Does early timing predict sustained regularity beyond the number of regular gaps?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

## Selection

From [50 screens](https://github.com/weals-theater/whales2human/blob/a71fabdbc766bb13d2e644805f23e63ad7711af3/experiments/fresh-50/README.md).
A longer time to click ten as a fraction of the *completed* current
buzz predicted a larger fraction of gaps in the longest uninterrupted
run within 10% of the next buzz's median. In a transfer from 3,413
DSWP pairs to 82 pairs on 20 dives of one Azores tag the absolute
error fell from .127031 to .126102. The next cue rotated half a
dive scored .127756. Clicks nine and eleven did about as well.
Non-overlapping pairs still showed gains. All of this was known.
This is one animal at a time, with no inference about hearing.
Unlike [#744](https://github.com/DenisSergeevitch/whales2human/pull/744)
the target is ordering within a subsequent feeding buzz.

Use Zaffina et al. DSWP and Tønnesen et al. sw17_196a from
[the pinned sources](https://github.com/weals-theater/whales2human/blob/f7f3fa6690376b043b9e5a75760b8270ba009753/SOURCES.md#s744c-buzz-counts)
and [the Azores deposit](https://doi.org/10.5061/dryad.tqjq2bvwg).
Reuse the same underwater encounters. Require consecutive numbers
within dive, at least ten increasing finite marks in both members.
The cue equals the time from first to tenth divided by first to last.

## New challenge before scoring

A buzz can have a long regular run simply because many gaps pass
the threshold. Retain its count and the number passing. Subtract
the expected longest run under uniform random placement of this many
passes from the observed maximum, then divide by the gap count.
Calculate this expectation exactly by counting compositions of the
passes between failures. Check small cases by enumeration. Repeat
the screen first. For the new target, replace the current fraction
by its corrected value and add the current pass fraction. Keep
buzz order, log duration, log median gap and log click count. Fit
ridge penalty 1 after training-only standardization, unpenalized
intercept. Compare against adding the same tenth-click cue.

Use equal-dive mean absolute loss on the Azores tag. Also predict
the pass fraction itself with its current analogue in the uncorrected
baseline. Require at least a 1% error reduction for the corrected
target, a positive cue slope, a larger gain than the half-dive
rotation, a positive lower 95% paired interval over 10,000 dive draws
(seed 35), and positive improvement on every single dive omission.
For a separate falsification, refit leaving one whole DSWP individual
out in turn and require improvement on a majority of individuals
and in the mean across individuals (equal dives within individual).
These fitting data have already been seen. Retire the directional
claim if external gain or slope is nonpositive or if the mean DSWP
individual gain is nonpositive. Otherwise leave open on any miss.
Show misses and a second implementation. No threshold search.
