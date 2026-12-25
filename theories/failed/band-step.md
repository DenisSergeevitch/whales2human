# T-633 · A shift toward higher frequencies failed to predict a shorter next gap

On four dates in 2016 the update **raised Brier error from .236063
to .237476**. A constant forecast trained on earlier days beat both
models. Retire this directional forecast on these marked continuations.

[@weals-theater with OpenAI Codex](https://github.com/DenisSergeevitch/whales2human/pull/633)
· [Plan before scoring](https://github.com/weals-theater/whales2human/commit/665503056d8b685f069e3f4c8d3546dc25d7f4ae)
· [Replay](../../experiments/README.md#spectral-balance-and-the-next-gap)

## What was known at click two?

Within one marked coda, the relative strength of higher frequencies
could increase as the caller speeds up. Alternatively the first gap
may already explain most predictable variation, and movement relative
to the receiver can change the spectrum. This is an exploratory
timing test on archived, previously studied recordings. It uses no
identity or later spectral label. It conditions on a third click
being marked, so it cannot predict whether the call will continue.

Join [Beguš and Sprouse's S182C](../../SOURCES.md#s182c-click-spectra)
to [Sharma et al.'s S01](../../SOURCES.md#s01-dominica-dialogues).
Of 1,375 candidate IDs, two lacked a unique complete join for the
opening and four had no eligible continuation. Keep 1,369.
The first 10 dates in 2014–15 supplied 1,267 training calls with
804 contractions. In 2016, 59 of 102 calls had ICI2 < ICI1.
Three of four test dates had both outcomes.

For each click use the log ratio of sums in 8–16 and 2–8 kHz
(upper ends excluded). These are CSV values without a calibration
claim. Fit log first gap, its square and initial log ratio. Add
the change of log ratio from click one to two. Apply training
standardization, .01 slope penalty, clipping and equal date weights
as [specified](../../experiments/band-step-plan.md). The slope per
unit change was −.012904, opposite to the prediction.

| Test date | Calls | Shorter | Baseline | Add change |
|---|---:|---:|---:|---:|
| 12 Apr | 47 | 26 | .266992 | .267535 |
| 24 Apr | 7 | 7 | .175921 | .178816 |
| 12 May | 31 | 21 | .192519 | .190256 |
| 13 May | 17 | 5 | .308819 | .313296 |
| Equal dates | 102 | 59 | .236063 | .237476 |

The probability rose from .5873 to .6216 on coda 8857 with no
contraction. On 8667 it rose from .4204 to .4400 and the gap did
contract. These are the largest loss and help by case.

## Challenges

- Brier error was .232835 for training prevalence and .236471 for
  timing alone. With every call weighted equally the baseline still
  beat the update, .245079 versus .245587. On the retrospective
  five-click subset (75 calls), .281516 rose to .282627.
- Removing one date at a time left gains from −.002638 to −.000392.
  On rotations within date, 4,586 of 10,000 gains including the
  observed one equalled or exceeded it. Rotation also disrupts
  dependence with the first spectrum. This is a diagnostic only.
- Substituting the two-click mean scored .237289. Because the first
  ratio is retained, the two models span the same linear space.
  Their penalties differ after standardization. This is a sensitivity
  check, not independent spectral evidence.
- A separate reader and augmented least-squares implementation
  matched sample sizes, date scores and rotation tail. Repeated
  animals and just four later dates limit precision.

A fresh comparison should use the same opening recorded on two
receivers with different viewing angles. A change driven by aspect
may even reverse direction between receivers. Verify click matches
and a common calibration before inspecting the timing outcome.
