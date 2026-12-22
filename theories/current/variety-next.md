# Does variety in four calls predict a change in the other voice?

T-546 · @Waland2 · [#546](https://github.com/DenisSergeevitch/whales2human/pull/546) · Exploratory follow-up to [T-27](https://github.com/DenisSergeevitch/whales2human/pull/27)

**Inconclusive.** The presumed tag wearer changed coda type on four of
51 turns. The forecast with the other voice's recent variety improved
on just one of those changes. That one turn accounted for the entire
average advantage. All 14 later turns were repeats.

[Plan before scoring](https://github.com/Waland2/whales2human/blob/a24174b33e890a9b9d96cdd8e602f2e7fbfd5197/experiments/variety-next-plan.md) ·
[Follow-up checks](../../experiments/variety-next-plan.md#after-the-first-score-452ea6c9) ·
[Replay and every miss](../../experiments/README.md#variety-in-four-calls)

## From a life-stage marker to a forecast

T-27 asked whether the expected number of types in a sample of 20 codas
(R20) could distinguish younger whales from adults. It could not justify
giving unnamed voices age labels. Here we ask whether variety changes
on a much shorter timescale shared by two voices.

Take the last four calls of one local voice A in a minute. Choose any
two. The fraction of the six pairs with different types equals **R2 − 1**.
Four repetitions give zero. Three different types with one repeated give
5/6. A later coverage check found at most 15 eligible calls for A in
the minute at these 51 decisions. Even going back to the start of the
recording section gave 20 calls on only 10 turns. We cannot carry
T-27's R20 cutoff into this setting.

Half a second after A's last marked click, forecast a change from the
last type used by B, the presumed wearer. Score only when B supplies
the very next annotated start within six seconds. This conditions on a
measurable return. Missing marks cannot tell us whether B stayed silent.

The baseline knows B's recent types, timing and movement, local activity,
A's latest count and duration, whether A matched B, and whether A just
switched. Earlier [#135](https://github.com/DenisSergeevitch/whales2human/pull/135)
and [#268](https://github.com/DenisSergeevitch/whales2human/pull/268) tested
immediate count changes. Here the extra information comes from **earlier
calls even when A's last two are identical**. Multiply the baseline odds
by 2 raised to the difference between A's variety and the training mean
for the same last-switch status. The weight was fixed in advance.

## One turn changes the result

Fit on other development dates and give each scored date equal weight.
Lower mean squared probability error (Brier score) is better. Savings
are baseline minus updated error. The last column drops the date's
scores while keeping the fitted forecasts fixed.

| Date and tag | Changes / turns | Baseline | Add A | Saving | Saving without date |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 · 106a | 1/1 | .017892 | .006590 | +.011303 | **−.000033** |
| 2014-04-24 · 114b | 0/3 | .000327 | .000306 | +.000020 | +.002224 |
| 2014-04-29 · 119b | 0/0 | — | — | — | — |
| 2015-03-02 · 061b | 3/25 | .093617 | .094365 | −.000747 | +.002377 |
| 2015-03-19 · 078a | 0/1 | .000576 | .000542 | +.000034 | +.002221 |
| 2015-03-26 · 085a | 0/13 | .003728 | .003462 | +.000266 | +.002174 |
| 2015-03-31 · 090a | 0/8 | .004603 | .004340 | +.000262 | +.002175 |
| **Development** | **4/51** | **.020124** | **.018267** | **+.001856** | |

We required at least five changes. The gain also missed .002 and
the 95% date bootstrap interval crossed zero (−.000280 to +.005705).
Only six dates contributed. Histories overlap, wearers can recur and
the bootstrap resamples date scores without refitting.

- **April 16.** In [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
  lines 3236, 3238, 3239 and 3240, voice 2 used 4R1, 6i, 5R1 and 5R1.
  Voice 1 was just as varied (9i, 9i, 10i, 7i). It switched to 4R2
  on line 3241, 2.952 s after issue. The baseline already gave the
  switch 86.6% and the update raised that to 91.9%. Both extrapolate.
  B's previous seven clicks fell outside the training range (49 fives
  and one six).
- **March 2.** All four A calls were alike before each of B's three
  switches. For target lines 81, 251 and 254 the update lowered the
  chances from 6.25% to 6.11%, 4.25% to 4.16% and 31.88% to 31.38%.
  The worst loss came on a repeat at line 1161 (11.16% to 14.79%).
- **Why 44 wins mislead.** Only five turns had any A variety. Two
  gave identical forecasts. Of the other three, only April 16 improved.
  The remaining 43 wins came from lowering the chance of a change
  when A repeated one type. Five turns got worse overall.

## Can we separate A from the shared situation?

Rotating A's variety within recording section, local voice and last
switch matched or beat the observed gain in 917 of 999 draws (add-one
tail .918). Only ten forecasts could move, all in sw061b003, all B
repeats. **The control left all four switches fixed.** Enumerating the
ten shifts after scoring gave nine at least as good, including the
original. This design cannot test the alignment of the four changes.

With another half second of clearance, gain was +.001961 on 47 turns.
Replacing types with counts on the same sample gave +.001750. Training
once on development, the separate 2016 tag 103a lost .000563 on two
turns. The six [spent dates](../../experiments/README.md#which-recordings-count)
gained .000226 on 12 turns over four dates. Pooled later gain +.000068
became −.000023 with extra clearance and −.000049 with counts.
A forecast of zero change would score perfectly on those repeats.

**After scoring** we substituted B's own variety for A's in the
extra term, keeping the baseline and A switch strata. The gain was
larger (+.002326). Reweighting information already available about
B can do at least as well here. Removing April 16 from training too
leaves no training switches for the March 2 fold, so a full refit
cannot be scored. The four possible refits saved .000012–.000135 each
on dates with only repeats. Neither check changes the verdict.

## Assignment and exclusions

The Dominica Sperm Whale Project recordings appear in both
[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) and S19A.
Use S01 catalogue types and S19A local roles, clock and gaps. S01
dialogues split sw061b00 into recording sections as in
[T-366](../failed/local-turn.md). We screened all tags before selecting
one per date. Each table flagged 109 rows with possible duplicate wearer
credits. Exclude either credit, incomplete or conflicting labels, close
competing clicks (≤2 ms) and W02 release buffers where known. Use
[Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture) file seconds
for depth, pitch and depth change. A finite trace alone cannot confirm
attachment. On 24/51 development turns B was still calling at A's
onset, on zero at issue. The forecasts assume that call boundaries and
catalogue labels are available. Their original construction may use
other dates. The count check still conditions on typed calls.

| First exclusion or outcome | Development | Later |
| --- | ---: | ---: |
| Selected calls / nominal clicks / recording sections | 2,461 / 14,015 / 103 | 618 / 3,309 / 50 |
| B starts, never cues | 950 | 226 |
| A candidates | 1,511 | 392 |
| Invalid role or gaps / untyped / competing / release | 10 / 153 / 146 / 33 | 1 / 29 / 34 / 0 |
| Tied or another start by issue | 337 | 65 |
| Too little history / history fails checks | 444 / 259 | 162 / 64 |
| No timely next start in section / other voice next / invalid B | 15 / 54 / 9 | 6 / 13 / 4 |
| Scored | 51 | 14 |

The activity count uses all marked non-B starts in the 30 s before A.
Only screened calls supply type histories. Numbered roles need
[independent verification](partner-switch.md).
The two type fields agree at both ends of all four changes. On April 16
the closest competing mark for any of the nine calls was 8.419 ms away.
None matched on 106b within 2 ms on all gaps. Direct paths, travel
time, who heard A and even the continuity of A's identity remain
unverified. This cannot establish a response.

Substituting Tweak's tag 078c yielded zero eligible turns from 36
non-wearer starts. [Gero, S27G](../../SOURCES.md#s27g-gero-thesis)
and [#26](../failed/listener-tempo.md) identify this younger wearer.
We have no age comparison. A decisive test needs new paired recordings
with independently identified callers of known ages and verified
arrivals. Require blocks with both varied and uniform A histories
after the same final switch status, and both changes and repeats by
B within those blocks. Then test A against the self-history update.
