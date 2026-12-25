# Does the size of a coda predict when another voice starts next?

[T-1105](https://github.com/DenisSergeevitch/whales2human/pull/1105) · @sergey-nechaev with Claude Code
· [Plan](../../experiments/size-wait-plan.md) · [Replay](../../experiments/README.md#coda-size-and-the-next-voice)
· 2026-12-22 · exploratory, reused recordings

**Retire this prediction.** A coda longer than its caller's usual one was
not followed sooner or later by another voice. On 480 codas from the
[Dominica dialogue table](../../SOURCES.md#s01-dominica-dialogues) the
silence after long codas was **0.13 s shorter** than after short ones (date-level
p = 0.25, 95% interval −0.48 to +0.24 s). Measured from the start of the
coda, the same comparison points the other way (+0.17 s, p = 0.26). The
silence before the coda did not differ either (+0.01 s, p = 0.98). The
frozen rule reads **no relation detected**.

The null has a size. A shift of 2 s would have been found in more than nine
runs out of ten, a shift of 1 s in a third to just over a half, and a shift of 0.5 s
rarely. So this rules out an effect of seconds and leaves a few hundred
milliseconds open.

## Why ask

In pulsar timing the size of a glitch in PSR J0537−6910 predicts the wait
until the next glitch and says almost nothing about the wait since the last
one ([Melatos, Howitt and Fulgenzi 2018](https://arxiv.org/abs/1809.03064);
[Fuentes, Espinoza and Reisenegger 2019](https://arxiv.org/abs/1907.09887)).
A relation that runs forward in time and not backward separates "the event
sets what follows" from "the event and its surroundings share a state". We
borrowed that comparison, not the physics.

One description printed in
[#1055](https://github.com/DenisSergeevitch/whales2human/pull/1055)
(unmerged) pointed the same way: a coda longer than its predecessor predicts
was followed by another role slightly more often. That was one of some
twenty printed comparisons. This is its own frozen test.

## What was measured

A **role** is the `Whale` label inside one recording. It is an annotation
label, not an identified animal, and nothing here says who heard what.

- **p** is a coda by role A. It is **long** if its duration is above the
  median of A's codas in that recording and **short** if below. Long codas
  were 0.30 s longer on average (mean length of all qualifying codas 0.87 s).
- **G+** is the silence from the end of p to the next start by another role.
- **G−** is the silence from the last end by another role to the start of p.
  It is G+ in reversed time.
- **Forward** is mean G+ after long codas minus mean G+ after short ones,
  inside one recording and role, with G− at most 2 s or above 2 s. This
  asks what size adds to what the past already says. **Backward** is the
  mirror image. **D** is forward minus backward.
- Another role must be found within 10 s on both sides, so no silence is
  inferred from an empty stretch of the annotation.
- The unit of the test is the recording date: an exact sign-flip test over
  dates on the weighted mean of the date values.

## Who was left out

The table has 3,840 codas in 219 recordings. 37 recordings repeat another
tag's view of the same exchange and were dropped, which leaves 3,396 codas.

| Left out | Codas |
| --- | ---: |
| Overlapped by another role's coda | 1,447 |
| No other role within 10 s on both sides | 812 |
| Role with fewer than six codas in the recording | 480 |
| At the role's median | 18 |
| No duration in the table | 8 |
| **Qualify** | **631** |

480 of the 631 sit in a stratum that holds both a long and a short coda.
**Two codas in five were overlapped by another role**, so a silence after
the coda exists for a minority. This test says nothing about those.

## Result

| | Seconds | Date-level p | 95% interval |
| --- | ---: | ---: | ---: |
| Forward, from the end of p | −0.127 | 0.25 | −0.48 to +0.24 |
| Forward, from the start of p | +0.173 | 0.26 | −0.28 to +0.44 |
| Backward | +0.007 | 0.98 | −0.66 to +0.75 |
| D | −0.151 | 0.32 | −0.74 to +0.32 |

Pooled without strata, the silence after p averaged 2.77 s for long codas
and 2.74 s for short ones. The silence before p averaged 2.87 s and 2.54 s.

The forward score changes sign with the point it is measured from. That is
what a start unrelated to the coda's length looks like. It agrees with two
earlier results here, where the true ending of a coda did not help time the
other voice ([T02 recipient clock](recipient-clock.md),
[T-721](pause-anchor.md)).

| Date | Split | Long | Short | Forward | Backward | D |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2015-03-02 | development | 127 | 144 | −0.133 | +0.036 | −0.169 |
| 2015-03-19 | development | 11 | 11 | −0.673 | −1.758 | +1.085 |
| 2015-03-26 | development | 23 | 28 | −0.100 | −0.036 | −0.064 |
| 2015-03-31 | development | 12 | 14 | −0.833 | −1.281 | +0.448 |
| 2015-04-01 | later | 16 | 14 | +0.278 | +1.608 | −1.330 |
| 2015-04-10 | later | 17 | 18 | +0.257 | −0.050 | +0.307 |

These six dates qualify with ten long and ten short codas. Forward is
negative on four and positive on two. Six more dates hold 45 codas between
them and enter the test with small weights. 2014-04-29 has none. 2015-03-02
holds 271 of the 480 codas, and one recording (sw061b003) holds 162 of the
631 that qualify.

### Checks fixed in the plan

None can change the reading.

| Check | Codas in strata | Forward | p | Backward | p | D | p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H = 5 s | 341 | −0.137 | 0.14 | −0.019 | 0.88 | −0.114 | 0.53 |
| H = 20 s | 613 | −0.274 | 0.44 | +0.564 | 0.20 | −0.855 | 0.10 |
| No own coda inside either silence | 334 | −0.231 | 0.23 | +0.166 | 0.053 | −0.402 | **0.027** |
| Click count in place of duration | 49 | +0.473 | 0.44 | −0.082 | 0.94 | +0.554 | 0.50 |
| Development dates | 384 | −0.173 | 0.16 | −0.127 | 0.47 | −0.049 | 0.81 |
| Later dates | 96 | +0.064 | 0.75 | +0.590 | 0.13 | −0.587 | 0.22 |
| Role 1 only | 188 | +0.034 | 0.91 | +0.215 | 0.33 | −0.239 | 0.48 |
| Without 2015-03-02 | 209 | −0.118 | 0.50 | −0.034 | 0.98 | −0.127 | 0.64 |

**One of these 24 values is below 0.05**, uncorrected. With no coda of the
caller's own inside either silence, D is −0.40 s. Its forward part is not
distinguishable from zero (p = 0.23), and from the start of p it is +0.04 s.
The larger part is backward: long codas came after slightly longer silences.
It was not a planned reading and is recorded as a description.

The within-stratum shuffle, which treats codas as independent, gives 0.34,
0.97 and 0.52 for forward, backward and D.

### Outside S01

The sw103a deployment (12 April 2016, [S19A](../../SOURCES.md#s19a-retagged-deployment))
has 134 codas. Eleven qualify and four sit in strata with both classes. It
says nothing either way.

## What this test could have found

Added after scoring with [size_wait_posthoc.py](../../experiments/size_wait_posthoc.py).
The two silences of each coda were reassigned at random among codas of the
same role and recording, which removes any real relation to size and keeps
the lengths, the dates and their imbalance. Then the other role was made to
start sooner or later after long codas, and the frozen reading was taken.

| Planted shift after long codas | Forward p < 0.05 | Reads "size predicts the next start" |
| --- | ---: | ---: |
| None | 18 of 300 | 1 of 300 |
| 0.5 s sooner | 118 | 32 |
| 1 s sooner | 253 | 104 |
| 2 s sooner | 300 | 277 |
| 0.5 s later | 139 | 56 |
| 1 s later | 270 | 168 |
| 2 s later | 300 | 288 |

The full reading is stricter than the forward test because it also asks for
an asymmetry and for the same result from the start of the coda. An advance
smaller than the coda's extra length (0.30 s here) cannot be told from a
start timed from the beginning of the coda. That limit is in the design.

## The rule changed once, before scoring

The first reading table asked that D exceed the difference in coda length.
On synthetic exchanges where the other role timed its start from the start
of p and ignored its size, that table read "size predicts the next start"
in **32 of 200** worlds. [Revision 2](../../experiments/size-wait-plan.md#revision-2-before-any-recording-was-scored)
replaced it before any recording was scored, and reads it in 0 of 200. Both
tables are kept in the plan and both can be replayed.

## Limits

- **Reused recordings.** All thirteen dates had been read for other
  questions, and the hint came from them. Nothing here is a confirmation or
  a replication.
- **One date dominates.** 2015-03-02 holds 56% of the scored codas. Without
  it the scores stay near zero.
- **Roles are labels.** A wrong role label turns a caller's own coda into
  "another voice". Times come from one tag and are not corrected for travel
  between whales. At 1.5 km/s a whale 300 m away hears a coda 0.2 s late,
  the same order as the difference in coda length.
- **Partial annotation.** A coda missing between p and its neighbour
  lengthens a measured silence. The test assumes this is no more common
  after long codas than after short ones.
- **Long and short mix type and tempo.** The table has no coda type. A long
  coda is usually another rhythm, not a stretched one. The click-count
  check has only 49 codas.
- **Not a forecast.** The caller's usual size is taken over the whole
  recording. A forecasting rule would need a reference from the past only.
- **Overlapped codas are untested.** They are the larger group.

## Replay

Python 3 standard library. `D` is a folder outside the checkout with the
two input files. Both are checked by SHA-256 before reading.

```sh
python3 -I experiments/size_wait.py --self-test
python3 -I experiments/size_wait.py --calibrate 200
python3 -I experiments/size_wait.py --dialogues "$D/S01/sperm-whale-dialogues.csv" \
    --retag "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/size_wait_posthoc.py --dialogues "$D/S01/sperm-whale-dialogues.csv"
```

Expect `READING: no relation detected`, forward −0.127 s (sign-flip p
0.2495 over 12 dates), backward +0.007 s (0.9800) and D −0.151 s (0.3213).
No manual steps. The scored run was replayed once and matched byte for byte.

## Credit

Field recordings by the Dominica Sperm Whale Project. Dialogue table from
Sharma et al. ([S01](../../SOURCES.md#s01-dominica-dialogues)). The sw103a
rows come from the retagged table of Assayag, Gero, Paradise and Diamant
([S19A](../../SOURCES.md#s19a-retagged-deployment)). The comparison of
forward and backward waiting times is from the pulsar glitch papers cited
above. No source rows are included here.
