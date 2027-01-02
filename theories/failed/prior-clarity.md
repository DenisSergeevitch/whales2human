# Can an earlier coda tell which listener gets the clearer signal?

[T02 · Shared rhythm](../current/shared-rhythm.md) · [#3685](https://github.com/DenisSergeevitch/whales2human/pull/3685)
· @ormeilu with OpenAI Codex · 27 December 2026 · exploratory

**The proposed substitute for local noise failed.** After a coda with
steady pulse spacing, the next coda stood out **5.13 and 6.85 dB less**
against the preceding background on the two channels of one tag. On
the separate paired tags, the rule favored one side in 10 of 73 windows.
It never switched sides within the same pair of excerpts. We still
cannot predict which wearer will start first.

[Plan before scoring](https://github.com/ormeilu/whales2human/blob/1a50bd38b92d5399abf80f65321655a3e0568b22/experiments/prior-clarity/plan.md)
· [Scorer](../../experiments/prior-clarity/score.py)
· [Independent recount](../../experiments/prior-clarity/check.py)

## Could steadier pulses indicate less masking?

[Two listeners](../current/two-listeners.md) found no paired ship-noise
ratings for a shared external coda. Copying one rating to the other
tag can [give the wrong comparison](noise-brackets.md). Conversely,
[#3441](https://github.com/DenisSergeevitch/whales2human/pull/3441)
(replacing #2285) found that quieter marks were harder to recover
on other recordings. A recorder effect can look like a whale effect.

We tried a measurement available from a *previous* coda. Each click
contains several pulses. If noise obscures them, successive estimates
of their spacing might vary. We borrowed [#685's rule](ipi-clarity.md).
Steady means the first three estimates span at most 0.09 ms. The
previous external coda must end 0.2–30 seconds before this one.
We expected a quieter background and at least 3 dB more contrast
after steady calls. This asks whether a measurement carries forward.
It does not repeat #685's test of response times.

### Check against sound on 2 March 2015

We matched [Assayag et al.'s S19A](../../SOURCES.md#s19a-retagged-deployment)
to [Paradise et al.'s WhAM clips, S07](../../SOURCES.md#s07-wham-clips)
on sw061b using [#748's inferred sequence](../current/audio-ipi.md).
Of 49 external marks with 5–40 clicks and positive gaps, seven came
first, two missed the time window and two failed the shared-click screen.
No other clips were lost to missing ratings, known lost clicks,
digital rails or zero power. The 38 sets of measured blocks do not overlap by tag time.
One call can be both a target and the next call’s prior. Two excerpts had only
steady priors (one and two clips). The other two supplied 35 comparisons
of a call with its history, all from **one deployment**.

For each channel, background is median block power 180–20 ms before
the first click. Contrast is the median power around the first three
clicks divided by that background, in dB. The table gives median after
steady minus median after unsteady. We weight excerpts equally. The
control averages all nonzero circular shifts of the earlier labels
within each excerpt. It keeps class counts and the recording fixed.

| Excerpt suffix | Steady / unsteady | Background 1 / 2 (dB) | Contrast 1 / 2 (dB) |
| --- | ---: | ---: | ---: |
| 7071 | 9 / 8 | +3.57 / +0.43 | −6.88 / −9.25 |
| 7223 | 13 / 5 | +0.58 / +2.66 | −3.37 / −4.44 |
| Mean | 22 / 13 | +2.07 / +1.54 | −5.13 / −6.85 |
| Shifted labels | same | +0.09 / −0.20 | +0.06 / +0.60 |

Both excerpts go against both predictions on both channels. Omitting
either leaves the other row. Omitting the date leaves no measurement.
The rotations provide a comparison within these excerpts, with no
estimate of uncertainty across encounters.

**After seeing the scores** we [specified a local role check](../../experiments/prior-clarity/plan.md).
Requiring the same bout and local role on both marks kept 26 of 38.
Only 7223 still had both classes, with the same 18 marks and the
same decreases. The other three groups had only steady priors.
This check lacks the planned two mixed excerpts. Role numbers can
pool voices, and range or orientation could change within a role.

A constant channel gain cancels in the ratio and in differences of
background levels within channel. The check cannot remove changing
gain, flow noise, other animals, reflected arrivals or differences in
frequency response. The signal windows include background. These are
broadband recorder measurements on already annotated clicks. Neither
a ship nor hearing by a whale can be identified this way.

## What changes in the two-listener test?

We reconstructed [#1063's selection](../../experiments/two-listeners-plan.md)
on S19A using all stored decimals. Of 111 reciprocal external matches,
92 had an earlier clock reference and 73 cleared the wearer activity
screen through 0.3 s after the local end. We required both tags' most
recent qualifying external marks to describe the same preceding coda.
The first three clicks of both marks on each tag must avoid competing
marks by more than 2 ms. A and B are the two tag names in lexical order.

| Date | Retained | Prior too old or too close | Shared click | Unmatched prior | Same rating | Favor A / B | Supported later starts among splits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 12 | 0 | 0 | 2 | 7 | 3 / 0 | 0 |
| 2015-03-19 | 3 | 0 | 0 | 1 | 1 | 0 / 1 | 0 |
| 2015-03-31 | 57 | 12 | 5 | 5 | 29 | 6 / 0 | 1 |
| 2015-04-01 | 1 | 0 | 0 | 0 | 1 | 0 / 0 | 0 |
| Total | 73 | 12 | 5 | 8 | 38 | 9 / 1 | 1 |

Exclusions count once, checking A before B. The one April 10 match
had no timing reference. The only supported later series in #1063
(31 March, 2.75 s after the cue) stays among the ten. No excerpt pair
ever favors both sides, exactly as with a fixed recorder preference.
Allowing shared clicks adds one B preference on March 31 but still
gives zero reversals and zero supported starts in reversing excerpts.
Dropping March 31 together with April 1 leaves four splits in 15 windows
and no supported start.

The apparent match on March 31 cannot validate a choice between wearers.
The earlier activity screen and within-excerpt comparison cannot isolate
each wearer's prior calling or movement. Unique matches use whole
deployments, so even these counts are retrospective. Direct paths,
continuous attachment, synchronized arrival bounds, an independent
third caller and complete follow-up are unresolved. Missing marks do
not mean silence. One date with a supported endpoint gives a best
possible one-sided fair-sign probability of 1/2. Neither a history
model nor its improvement can be scored here.

A new test needs independently located callers and continuously tracked
wearers, calibrated noise before each arrival and click contrast on
both tags. Look for changes of the clearer side within a pair. With
identities fixed before any response, predict the first distinct wearer
start 0.3–3 s after the end. On held-out encounters compare with both
whales' earlier calls, movement and shared circumstances alone, using a
separate receiver to detect starts that local noise could hide.

## Replay

Python 3.12 or later, standard library and curl. Use an empty directory
outside the checkout. The Dominica Sperm Whale Project collected the
recordings. S19A has unclear separate data terms. S07 is CC BY 4.0.
These [registered dates](../../tools/encounters.csv) are reused, including
the S01, S06 and S82R views. No additional recordings or tests of new
encounters. No input data are redistributed.

```sh
mkdir -p ../prior-clarity-inputs
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o ../prior-clarity-inputs/retagged.csv
python3 -IB experiments/prior-clarity/score.py ../prior-clarity-inputs --fetch
python3 -IB experiments/prior-clarity/score.py ../prior-clarity-inputs
python3 -IB experiments/prior-clarity/check.py ../prior-clarity-inputs
```

The fetch step selects 38 clips and verifies the [existing hashes](../../experiments/stereo-caller-label.sha256).
The second program independently rebuilds the five matched dates using
rational times and measures the WAVs with integer sums. It reproduced
111/73/10/0 and 111/73/11/0 with shared clicks allowed, including the
single supported window identified by #1063. Both mean differences and
the rotation controls agreed to six decimal places on both channels.
