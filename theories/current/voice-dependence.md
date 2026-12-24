# T-1027 · How much dependence between voices do the annotations hold at all?

**A great deal, almost all of it timing, and most of it has one shape.** Taken together, the timing of one voice against another separates 45 of 47 Dominica exchanges from copies of themselves with the voices displaced. The mean is positive on all seven dates as first counted, and on six or seven of seven once each exchange is counted once, so the date-level test is not met for every choice of view. Voices start within half a second of each other about twice as often as their rhythms explain, then **half as often 1–3 s apart**, then **1.4 times as often 3–4 s apart**, and nothing beyond 4 s. Click counts, durations and tempos of neighbouring codas add nothing that survives the tighter control.

**The frozen reading is "structure beyond the co-onset count", and that reading claims too much.** A voice that starts with another and then just keeps its own rhythm produces the same hole and the same rebound, and passes the same test. That shadow reproduces the shape and most of the depth. Whether the rest is a second dependence is the open question.

**Corrected after review: 6 of the 47 recordings are second-tag views of the same exchange.** Counting each exchange once leaves 41, and nothing above changes in kind: the test separates 38 to 40 of 41, on 6 or 7 of 7 dates, with the same ratios. [Details](#correction-after-review).

Exploratory · [plan](../../experiments/voice-dependence-plan.md) frozen in `3fa6c4b`, scorer in `9f1c039`, both before any of these statistics existed on S01 · @sergey-nechaev · [#1027](https://github.com/DenisSergeevitch/whales2human/pull/1027)

## Why one test

This repository tests one feature per pull request, each with its own false-alarm budget. Nobody had asked how much dependence between voices there is in total. The test compares each exchange with **twins** of itself: every local role keeps its own rhythm, click counts and durations, and the roles are displaced against each other. A linear score learned on the other six dates then has to tell the real exchange from its twins. The count of near-simultaneous starts, already reported in [#902](https://github.com/DenisSergeevitch/whales2human/pull/902) and [#1002](https://github.com/DenisSergeevitch/whales2human/pull/1002) (open, unmerged), is the positive control and is kept out of the primary score.

Two families of twins: displaced by 2–10 s, the null those two results used, and by 0.5–2 s.

## Result

153 development recordings of [S01](../../SOURCES.md#s01-dominica-dialogues): 60 have one role, 42 lack two roles with five codas, 4 span under 30 s. **47 exchanges on 7 dates** remain.

| Held-out score | Twins 0.5–2 s | Twins 2–10 s |
| --- | --- | --- |
| Positive control: co-onset count | 40/47 positive, p 0.0001 | 40/47, p 0.0001 |
| **Primary: the other 17 features** | 46/47, p 0.0001 | **45/47, p 0.0001** |
| timing features alone | 46/47, p 0.0001 | 45/47, p 0.0001 |
| mark features alone | 21/47, p 0.34 | 32/47, p 0.035 |

The primary is positive on **7 of 7 dates** and with any one date removed. Frozen reading: **structure beyond the co-onset count, fine.**

Pooled pair counts, real over twin mean:

| Starts of two voices | Real | Twins 2–10 s | Ratio | Ratio, twins 0.5–2 s |
| --- | ---: | ---: | ---: | ---: |
| under 0.5 s apart | 453 | 229.3 | **1.98** | 2.39 |
| 0.5–1 s | 245 | 228.8 | 1.07 | 1.07 |
| 1–1.5 s | 128 | 228.3 | **0.56** | 0.49 |
| 1.5–2 s | 140 | 227.2 | **0.62** | 0.52 |
| 2–3 s | 252 | 452.0 | **0.56** | 0.51 |
| 3–4 s | 626 | 451.4 | **1.39** | 1.49 |
| 4–6 s | 960 | 895.4 | 1.07 | 1.04 |
| 6–10 s | 1,812 | 1,764.1 | 1.03 | 1.01 |

Measured from the end of one voice's coda to the next start of another, the same picture: 0.64, 0.43 and 0.61 in the first two seconds, 1.39 at 2–4 s.

## Two things this settles

- **The co-onset excess is fine-scale.** Twins displaced by 2–10 s cannot tell near-simultaneous starts from shared short bouts: on synthetic voices that share 30 s bouts and nothing else, they flag the co-onset count in 45 of 60 worlds and the primary in 60 of 60. That was an untested weakness of #902 and of my own T-1002. Against twins displaced by only 0.5–2 s the count is still 2.39 times higher, where shared bouts alone give 1.05. Read that ratio correctly, though: tight twins borrow their baseline from the 0.5–2.5 s neighbourhood, which is the hole, so it is a peak-to-hole contrast.
- **Marks carry little.** Whether a coda matches the click count, duration or tempo of another voice's nearby coda does not separate real exchanges from tight twins (p 0.34). The p 0.035 against 2–10 s twins is the family that flags shared bouts, and it was not a planned reading.

## Why the frozen reading claims too much

The plan set the co-onset *count* aside. It did not set aside what a co-onset does next. Own-role gaps in these exchanges sit tightly at 3–5 s (median 4.3 s; 63% between 3 and 5 s). If voice B starts with voice A and then simply keeps its own rhythm, B is mechanically absent 1–3 s after A and back one cycle later. That is the co-onset seen again through B's own rhythm, not a second dependence.

**Post hoc**, after the scored run ([`voice_dependence_posthoc.py`](../../experiments/voice_dependence_posthoc.py)): I built that shadow and nothing else. Synthetic independent voices in which one sometimes resets its phase to the other give a co-onset ratio of 1.84, ratios of 0.69–0.72 at 0.5–2 s and 1.10 at 3–4 s, and **pass the frozen primary in 47 of 49 exchanges.** So the primary reading cannot distinguish a shadow from a second dependence. That is a flaw in my plan.

Then the same shadow on S01's own rhythms: displace the roles by 20–60 s, add phase resets, ten copies per setting (49 twins each, so S01's own ratios differ slightly from the table above).

| | S01 | Shadow matched on co-onsets (rate 0.2) | Shadow at rate 0.4 |
| --- | ---: | ---: | ---: |
| co-onset count | 1.92 | 2.07–2.32 | 2.61–2.98 |
| starts 0.5–1 s apart | 1.07 | 0.61–0.83 | 0.51–0.65 |
| 1–1.5 s | 0.57 | 0.56–0.81 | 0.47–0.61 |
| 2–3 s | 0.56 | 0.67–0.77 | 0.51–0.62 |
| 3–4 s | 1.38 | 1.16–1.33 | 1.22–1.33 |
| end-to-start 0.5–1 s | 0.43 | 0.59–0.77 | 0.43–0.68 |
| end-to-start 2–4 s | 1.38 | 1.20–1.30 | 1.28–1.37 |

The shadow gives the right shape and most of the depth. It does not give all of it: to dig the hole S01 has, it needs half again as many co-onsets as S01 has. Across fifteen settings (three synchrony widths, five rates) the closest still leaves 6 of 12 bins outside the range of its ten copies. **At a matched co-onset level S01 is shorter of starts 2–3 s apart, and richer at 3–4 s, than this shadow predicts.**

I do not claim that remainder. The rival family is hand-built, tuned after seeing the data, and missing an obvious member: two voices that stay locked for several cycles. Deleting every coda that takes part in a co-onset does not settle it either, because the deletion by itself biases what is left (independent synthetic voices then show ratios of 1.6–1.9 at 1–2 s).

## Sensitivity and false alarms

Known dependences planted in copies of S01 with the roles displaced by 20–60 s, share of worlds detected:

| Planted | Twins 0.5–2 s | Twins 2–10 s |
| --- | ---: | ---: |
| nothing | 4/20 | 2/20 |
| reply after 10% of codas | 3/10 | 1/10 |
| reply after 20% | 10/10 | 9/10 |
| reply after 40% | 10/10 | 10/10 |
| copied click count and duration, 10% | 1/10 | 2/10 |
| copied, 20% | 2/10 | 3/10 |
| copied, 40% | 8/10 | 9/10 |

- **False alarms run above 5%** on copies shaped like the data, 4 in 20 under tight twins. The S01 result is far outside that noise, but a marginal p from this instrument should not be trusted.
- **Marks are bounded weakly.** The test would miss copying that touches fewer than about a third of neighbouring codas.
- **Weights have no floor.** In one displaced copy a nearly constant feature received an enormous weight. The S01 scores are unaffected (date means between +1.1 and +10.1).

## One bug, disclosed

The first scored run printed a planted table in which every cell was detected, including "nothing planted". A variable was overwritten inside a loop, so those worlds were the real data. The fix touches only the planting function; everything the scorer prints up to and including the reading is byte-identical before and after.

## What this does not show

- It is a statement about annotations: role labels, onsets, durations and click counts on one recorder. A recorder is not a listener, and nothing here says when either sound reached the other animal.
- Exchanges within a date are not independent; the sign-flip treats them as if they were. The date-level statement is the number of dates with a positive mean: seven of seven as first counted, six or seven of seven once each exchange is counted once. The plan says a date-level sign test needs seven of seven, and six of seven gives a one-sided p = 0.0625. **The date-level test is therefore not met for every choice of view.** The date that varies is 2014-04-24, which has a single eligible exchange: its score is not positive in 32 of the 64 choices of view with the 2–10 s copies and in 48 of 64 with the 0.5–2 s copies. No other date changes sign. In the [maintainer's reruns](https://github.com/DenisSergeevitch/whales2human/pull/1027#pullrequestreview-6453861852) it also changed sign with the random seed.
- S01 annotates recordings that #902 and [#929](https://github.com/DenisSergeevitch/whales2human/pull/929) scored through S19A. This reproduces their timing patterns on another annotation. It is not a replication.
- #929 reports a shortage of 0.79 and a return of 1.26 **after** modelling the wearer's own cycle. That is the right kind of control for this shadow, and its figures are much closer to 1 than the raw 0.43–0.66 and 1.38 here, as a mostly-shadow raw pattern predicts. Nothing here contradicts it.
- No discovery changes and no progress-bar check moves on a timing correlation.

## Correction after review

**Each exchange counted once.** [@siriusfreak's review of T-1002](https://github.com/DenisSergeevitch/whales2human/pull/1002#pullrequestreview-6446454990) found recordings on these dates that are the same codas on two tags at a constant clock offset. Six such pairs are among the 47 here: five on 31 March 2015 (090a and 090b, offset −1449.65 to −1449.80 s) and one on 29 April 2014 (119a and 119b, −1870.16 s), with 165 of 166 onsets matching within 0.1 s. Counting both breaks [the rule on duplicate views](../../experiments/README.md#which-recordings-count). The frozen numbers above stay as first reported; over all 64 ways of keeping one view per exchange ([script](../../experiments/voice_dependence_review.py)):

| | First report, 47 recordings | One view per exchange, 41 |
| --- | --- | --- |
| Primary, 2–10 s copies | 45 of 47 positive, p 0.0001 | 38–39 of 41, p 0.0001 |
| Primary, 0.5–2 s copies | 46 of 47, p 0.0001 | 39–40 of 41, p 0.0001 |
| Dates with a positive mean | 7 of 7 | 6–7 of 7 (2014-04-24, one exchange, is not positive in 32 and 48 of 64 choices) |
| Marks alone, 0.5–2 s copies | p 0.34 | p 0.09 to 0.62 |
| Marks alone, 2–10 s copies | p 0.035 | p 0.039 to 0.087 |
| Starts under 0.5 s apart | 1.98× (2.39× tight) | 1.91–1.94× (2.28–2.30× tight) |
| Starts 1–3 s apart | 0.56–0.62× | 0.56–0.64× |
| Starts 3–4 s apart | 1.39× | 1.37–1.38× |

The reading and the shape are unchanged.

**The shadow comparison on the same unit** (asked for by @RenatBogdanov). The post hoc shadow table above was computed on the 47 recordings, so it did not share a unit with the corrected primary. Repeated for all 64 ways of keeping one view per exchange, 41 exchanges each, same construction and seed (`voice_dependence_review.py --shadow`):

| | S01, 41 exchanges | Shadow matched on co-onsets (rate 0.2), lowest and highest copy | S01 outside the shadow's range |
| --- | ---: | ---: | ---: |
| co-onset count | 1.85–1.88 | 1.70–2.03 to 2.11–2.34 | 54 of 64 choices |
| starts 0.5–1 s apart | 1.07–1.09 | 0.57–0.72 to 0.79–0.97 | 64 of 64 |
| 1–1.5 s | 0.57–0.58 | 0.52–0.69 to 0.74–0.90 | 47 of 64 |
| 2–3 s | 0.58–0.59 | 0.59–0.73 to 0.76–0.90 | 63 of 64 |
| 3–4 s | 1.36–1.38 | 1.06–1.19 to 1.24–1.40 | 61 of 64 |
| end-to-start 0.5–1 s | 0.43–0.45 | 0.47–0.67 to 0.75–0.94 | 64 of 64 |
| end-to-start 2–4 s | 1.36–1.37 | 1.09–1.20 to 1.23–1.36 | 64 of 64 |

At rate 0.4 the shadow reaches S01's hole at 2–3 s (S01 outside in 1 of 64 choices) only with a co-onset ratio of 2.48–3.11 against S01's 1.85–1.88. Over the same fifteen settings, on the choice that keeps the larger view of each pair, the closest shadow again leaves 6 of 12 bins outside. So the statement above holds on 41 exchanges as it did on 47: at a matched co-onset level S01 is shorter of starts 2–3 s apart and richer at 3–4 s than this shadow predicts.

This is still post hoc, on a hand-built rival family tuned after the data were seen. It is not an independent confirmation of anything, and the remainder stays unclaimed.

**What the co-onset control does not test.** [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1027#issuecomment-7924021771) showed that the sign of the pooled co-onset excess is fixed by the start times alone. Of the 453 pairs of starts under half a second apart, 441 are codas that overlap in time, so they must carry different labels whoever called them. For every labelling that respects that, the expected count in copies displaced by 0.5–2 s is below 388.2. The excess therefore says the pooled stream holds more near-simultaneous starts than displacement can produce; it does not check the role labels or each role's rhythm. Its size, and the 17-feature score, still depend on them.

## What a decisive test needs

1. **A stated rival, before the data.** Each voice's start hazard given the time since **its own** last start, plus one term for starting with another voice. Whatever the other voice's timing adds beyond that is the remainder; the shadow is absorbed by construction.
2. **A locked-pair rival** in which co-onsets come in runs, fitted to the run lengths in the data.
3. **Dates not used here**, with the rule fixed first.

Any forecast in this repository of when one voice starts after another on these recordings should carry the same control: the raw lag pattern is mostly what one voice's rhythm does to a co-onset.

## Replay

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/voice_dependence.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --power
python3 -I experiments/voice_dependence_posthoc.py --dialogues "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/voice_dependence.py --calibrate
python3 -I experiments/voice_dependence_review.py --dialogues "$D/S01/sperm-whale-dialogues.csv"
```

Fixed seeds, standard library only; about one, one and a half, two, and two minutes. The last command was written after review and rescores every way of keeping one view per exchange.

[Plan](../../experiments/voice-dependence-plan.md) · [Replay](../../experiments/README.md#dependence-between-voices) · [Log](../../LOG.md) · [Source](../../SOURCES.md#s01-dominica-dialogues)
