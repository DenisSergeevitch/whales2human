# Plan: does a whale stop calling when nobody answers?

Owner @ponikarovskii. Written 2026-12-22 by Claude Code (Claude Opus 5.6) **before any link between the cue and the outcome was computed**. Status: **exploratory**. Every date in this table has been scored in this repository for other questions, so nothing here is a held-out test.

## Question

A tag wearer has been calling in company. It ends a coda, and for the last ten seconds no other whale has started one. Does it now fall silent sooner than after a coda that came with a recent voice, or does it call again?

Two readings predict opposite signs.

- **Conversation.** Partners' silence ends the exchange, so the wearer stops more often.
- **Contact call.** An unanswered call is repeated, so the wearer stops less often. Japanese macaques repeat unanswered coos ([Koda 2004](https://doi.org/10.1163/1568539042729685), [Sugiura 2007](https://doi.org/10.1111/j.1439-0310.2007.01349.x)).

- **Acoustic distinction:** other voices' coda starts in the last 10 s, none against at least one. Rhythm and count are not used.
- **Prediction time:** the end `t` of the wearer's coda. Only codas started by `t` count.
- **Caller and recipient:** the other voices are the callers. The wearer is the recipient, and its behaviour is scored.
- **Behaviour and horizon:** *stop* means no wearer coda starts in `(t, t + 60 s]`.

Nearest earlier work: [matched reply](../theories/failed/matched-reply.md) asked whether the wearer calls again within 10 s. [Omnibus voices](../theories/failed/omnibus-voices.md) modelled the next start within gaps of at most 30 s and left longer silences out. Stops were not scored in either.

## Strongest rivals

1. **Shared sessions.** Whales start and stop together. Near the end of a session everyone is quieter and everyone stops, with no reaction at all. A process that only shares its beginning and end looks the same with time turned round, and a reaction does not. So the same scorer also reads the recordings backwards: is this the wearer's *first* coda for 60 s, given that no other voice *ends* in the 10 s after the start of the wearer's coda? Forward effect `F`, backward effect `R`, `D = F - R`.
2. **Fading.** Calling thins toward the end of a session, which is not symmetric in time. It does so here (below), so `D > 0` alone proves nothing. `D` must beat invented whales that fade as much as real ones could and ignore each other.
3. **Leaving together.** All voices stop because the group dives. Checked against wearer depth only if the main rule passes.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`: `Tag`, `Date`, `TsTo`, `Duration`, `nClicks`, `ICI1`–`ICI40`, `Focal`, `Bout`.
- [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) focal echolocation clicks, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`: only the last click time of each tag, to show that recording went on after its last coda.

**Is silence readable?** `TsTo` runs from tag-on through the whole deployment, and `Bout` numbers the coda bouts of a tag 1, 2, 3 … in clock order. An unbroken run of numbers means that no catalogued bout lies between two others. It does not mean that no whale called. Where a number is missing, the time between its neighbours is a hole.

## Units and rules

- **Decision:** each wearer coda with at least one other voice started in `(t - 60, t - 10]`.
- **Left out, in both directions of time:** 133b, which has no wearer flags. Codas credited to the wearers of two tags on one date (equal count, every interval within 2 ms). Codas whose window from 60 s before the start to 60 s after the end touches a hole or tag-on. Codas whose outcome depends on a doubly credited coda. The end of 106a, whose last coda is later than its last S429C click. All other tags have clicks at least 60 s past the last wearer coda.
- **Session:** codas of all voices on a tag with less than 60 s of silence between them. Sessions of two tags that share a coda are one session. Sessions are the units of every shuffle. Dates are the held-out groups.
- **History model:** ridge logistic regression (penalty 1 on standardised columns), fitted without the scored date, on forward and backward decisions together and without telling it which is which. Inputs: log gap since the wearer's previous coda (60 s if none), whether there was one, log count of wearer codas in the last 60 s, log count of other codas from 60 to 10 s ago, log time since the session began.
- **Effect:** mean of (stop minus forecast) after unanswered codas minus the same after answered codas, within date, dates weighted by `n1 n0 / (n1 + n0)`.
- **p for F:** signs of whole sessions flipped, 20,000 draws, two-sided. **p for D:** the direction of time of whole sessions flipped, 20,000 draws, two-sided. Intervals: 10,000 session bootstraps. Seed 20261222.

## Seen before this plan

Counts only, each taken without the other: 925 decisions in 65 sessions on 14 dates, 69 stops, 153 unanswered. Backwards: 923, 63 and 139. sw061b gives 342 of the decisions.

Mean position of the inner codas of a session, 0 at its first and 1 at its last: all voices .461 [.446, .476], wearer .444 [.427, .462], others .478 [.460, .494]. If the rate falls in a straight line, the wearer slows by 50% (at most 61%) and the others by 24% (at most 39%).

Invented whales on the real session sizes, 400 runs (`--simulate`):

| World | F | R | D | Passes |
| --- | ---: | ---: | ---: | ---: |
| share sessions, fade at the upper bound | +.021 | −.014 | +.035 | 3.7% |
| share sessions, fade as measured | +.011 | −.008 | +.019 | 1.3% |
| share sessions, no fading | +.001 | .000 | +.001 | 0.0% |
| as measured, and 5% quit after an unanswered coda | +.052 | −.006 | +.058 | 22% |
| 10% quit | +.098 | −.005 | +.103 | 65% |
| 20% quit | +.185 | −.004 | +.189 | 98% |

The 95th percentile of `D` in the first row is **+.083**. A reaction in fewer than one unanswered coda in ten can be missed.

## Reading, fixed now

- **Stops when unanswered:** `F > 0` with p ≤ .05, `D > 0` with p ≤ .05, `D > .083`, and both `F` and `D` above zero without sw061b.
- **Calls again when unanswered:** `F < 0` with p ≤ .05, `D < 0` with p ≤ .05, and both below zero without sw061b.
- **Shared sessions or fading are enough:** `F > 0` with p ≤ .05 and the first rule not met.
- **No detectable relation:** anything else.

Reported and not used for the reading: cue 5, 15 and 20 s, stop 30 and 120 s, each date left out, dates weighted equally, change in held-out log loss when the cue is added to the history model, unanswered codas after which the wearer went on and answered ones after which it stopped.

## Attempts to break the result

1. A second scorer written from this page in another style, without importing the first.
2. Every date deleted in turn, and sw061b deleted.
3. If the first rule is met: wearer depth in the next minutes, for a joint departure.
4. Missed codas of other voices: where two tags on one date share a clock, whether "unanswered" on one tag is also unanswered on the other.

## Limits

Observational. Timing cannot show that the wearer heard, expected or missed an answer. "Other voices" are annotator labels, several whales can stand behind them, and a coda missed by the annotators turns an answered call into an unanswered one, which pulls `F` toward zero.
