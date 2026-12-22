# T-631 · No reliable slowdown forecast when another voice entered

**Inconclusive.** At the wearer's third click, we expected a recent
entry by another voice to predict slower vertical movement. The
fitted entry coefficient was positive in all ten held-out dates
with entries. Adding the cue cut squared log error by just **0.18%**
on 188 such occasions. Five dates improved and five worsened.
We set aside the proposed slowdown rule.

[@weals-theater with OpenAI Codex](https://github.com/DenisSergeevitch/whales2human/pull/631)
· [Plan before scoring](https://github.com/weals-theater/whales2human/commit/f01e5fc65ec5338775079d0c7a851f32b6291de9)
· [Replay](../../experiments/README.md#another-voice-during-the-wearers-opening)
· Exploratory on reused dates

## A possible listener already making a call

[Earlier work](https://github.com/DenisSergeevitch/whales2human/pull/453)
started at the other voice's onset. Here the potential listener is
already making a coda when another annotated source enters. At the
wearer's third click we use its own first two gaps and their total
to control for the time another voice had to enter. Slower movement
could also reflect dive phase or a change already underway.

Use [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture).
Use one tag on each of 12 dates. Focal 1.0 marks the wearer and
0.0 another recorded source. Count an entry strictly after click one
and at least 20 ms before click three. An annotation may reflect an
echo, misassignment or a common activity. These arrival times do
not establish hearing. Role and coda boundaries are retrospective.

Of 1078 wearer openings, exclude 12 with a competing onset within
2 ms of any of the three marks, four more with an onset in the last
20 ms and 25 more without the required pressure window. Apply these
onset checks only through the decision time. An absent annotation
does not prove silence. There were 1037 eligible cases. Entries in
061b and 085a account for 133 of 188 cued rows. Dates 114a and
097a supply observations without cues only.

Use the last 10 Hz sample at or before click three as index i.
Fit a line to depth in metres against time in seconds from i+11 to
i+31 inclusive. Predict ln(1 + absolute slope). This 2 s interval
starts at least one second after the decision. A low slope can
mean a reversal or travelling horizontally at speed. We do not
estimate total swimming speed.

## Comparison on identical occasions

The baseline includes log opening gaps and log opening duration,
depth, signed and absolute slopes over the three previous 2 s windows,
and log one plus counts of starts by each role in the ten seconds
before the wearer started. Compare with adding one entry indicator.
Train on all eligible rows from the other dates and average within
date before giving dates equal weight. Standardise using weighted
training means and population SDs. Minimise weighted squared error
plus .01 times the sum of squared standardised slopes. Leave the
intercept free and floor predictions at zero.

| Held-out tag | Entry / all | Baseline MSE on entries | With entry |
|---|---:|---:|---:|
| 061b | 83 / 401 | .0042984 | .0043014 |
| 078a | 10 / 68 | .0028414 | .0028270 |
| 085a | 50 / 197 | .0049661 | .0052147 |
| 090a | 19 / 138 | .0061454 | .0061008 |
| 091a | 6 / 56 | .0016329 | .0018081 |
| 100a | 5 / 24 | .0017956 | .0016009 |
| 103a | 11 / 47 | .0006765 | .0007080 |
| 106a | 2 / 24 | .0032120 | .0030276 |
| 115b | 1 / 7 | .0007804 | .0004701 |
| 119a | 1 / 59 | .0021408 | .0023791 |
| Equal date | 188 entries | .0028489 | .0028438 |

Repeating the last observed slope magnitude scored .0049340.
For absolute errors in m/s, persistence did best at .05139,
versus .06661 for the baseline and .06573 with entry. Across
all 1037 rows the entry model scored .0057380 against .0057357
without it and .0040128 from persistence.

The primary gain of .00000516 missed the planned 1% threshold.
Omit one test date without refitting and the gain ranges from
−.00002874 to +.00003335. Under independent symmetric date effects
473 of 1024 whole-date sign assignments did at least as well.
The same animals can recur and nearby pressure windows can overlap.

Among cued cases 85 predictions improved and 103 worsened.
On S19A line 1912 with entry 1913, the forecast rose from .129
to .135 m/s against .611 observed. On line 361 with entry 362,
it rose from .332 to .339 against .043 observed. These are the
largest individual help and harm by squared log error. Header is
line one.

## Did the change begin earlier?

On the 108 cued openings lasting at most .8 s, nine dates,
adding entry worsened the future score, .002187 → .002245.
We repeated the comparison shifting pressure four seconds earlier
while keeping the same acoustic selection. The shifted target
ends before the opening. Error also rose there, .013784 → .013952.
The entry coefficient was negative on eight of nine shifted folds,
so apparent slowing could precede the sound.

Dropping all first-gap entries and refitting left 918 cases,
including 69 second-gap entries across eight dates. On those entries
error rose from .002821 to .002986. None of these controls rescues
the proposed forecast.

Codex designed and ran the test. A second implementation used
decimal timing, mirrored depth differences and augmented least
squares. It recovered the same selections and all 2992 model rows
including controls, with forecasts agreeing within 5 × 10⁻¹⁴ in
log units. The rows reuse observations. A stronger test needs new
paired recordings with verified separate calls and a checked pressure
clock. Match the wearer's speed and opening duration before entry
and test whether a change starts only after the other call arrives.
