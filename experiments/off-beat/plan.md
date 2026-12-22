# Plan · Does a listener follow the sound, or the beat?

Frozen before any joining count, hazard or gain split by on-beat and off-beat onsets was
computed. **Exploratory.** Every recording here has been scored before by other tests, so
nothing below can confirm a new pattern on fresh encounters. The owner and PR number are
unassigned until the PR exists.

## Question

[T-737](../../theories/current/wearer-join.md) found that a tagged whale B (the *wearer*)
starts a coda about 2.5 times as often in the second after another whale A begins one, at
equal time since B's own last coda ended. [T-865](../../theories/current/lead-placebo.md)
found that an onset B had *not yet* heard carries more than half of that association. Two
explanations remain, and on the average onset they predict the same thing.

- **H_sound.** B reacts to the click it hears. It should not matter whether A was on time.
- **H_beat.** A and B keep a common beat. A's click only marks when B was going to start.

They come apart when **A breaks its own beat**. If A starts well before or after its recent
rhythm predicts, H_sound says B still follows the actual click. H_beat says the misplaced
click tells B's start nothing, while the moment A *should* have started still does.
[First beat](../../theories/current/first-beat.md#what-would-distinguish-the-explanations)
names this comparison as the one that would separate the explanations. It has not been run.
[T-1243](https://github.com/DenisSergeevitch/whales2human/pull/1243) (open) forecasts B from A's projected beat
when A is silent. It does not ask what happens when A is off that beat.

| World | Heard off-beat onset | Unheard off-beat onset | Projected beat |
| --- | --- | --- | --- |
| H_sound | raises B's rate | no change | no change |
| H_beat | no change | no change | raises B's rate |
| Both shift together, or each follows the other | raises | raises about equally | either |

## Definitions

- **Data.** [S19A](../../SOURCES.md#s19a-retagged-deployment), 2014–2016 Dominica tags.
  [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` supplies `Date` only.
  Both are checked against [wearer-join.sha256](../wearer-join.sha256).
- **Listener B** is the tag wearer (`Focal` = 1). **Caller A** is any other local role
  (`Focal` = 0, `Whale` number within one tag). The role number is not an animal's identity.
- **Case.** The parent's wearer silence intervals, unchanged, by calling
  [`wearer_join.py`](../wearer_join.py) for loading, duplicate flags and intervals. The gate
  below must reproduce the parent before anything new is read.
- **A's beat.** Take A's two latest starts s2 < s1 on this tag before the start s being
  labelled. Period p = s1 − s2 must be 1.5–8 s and s − s1 at most 12 s. The beat is s1 + p
  and s1 + 2p, so that one skipped turn can still be on the beat.
- **On-beat**: s is within 0.5 s of s1 + p or s1 + 2p. **Off-beat**: a valid beat exists and
  s misses both by more than 0.5 s. **No beat**: no valid beat. Labels use only A's marks up
  to s.
- **Heard** at time t: first click arrives in (t − 1, t]. **Unheard**: in (t, t + 1]. The tag
  is on B, so arrival at the tag is arrival at B. An unheard onset is a placebo that uses
  the future. It is never part of a forecast.

## Model

The parent's Cox model: clock = time since B's own last coda ended, a free baseline per tag,
Breslow ties, ridge λ = 1. All base covariates use marks at or before t.

- Parent base: another coda ended in the last 2 s; log counts of other ends 2–60 s ago, of
  other onsets 1–60 s ago and of B's own ends in 60 s.
- **Added here, B's own beat**: `due` = t within 0.5 s of B's start + B's last period (period
  1.5–8 s, same activity cluster), and `nodue` = no such period.
- **Added here, A's beat**: `beat` = t within 0.5 s of s1 + p or s1 + 2p for some role A whose
  s1 is before t.
- Cues: six indicators, heard and unheard × on-beat, off-beat, no beat.

**Primary quantities.** HR(heard off-beat), and the ratio R = HR(heard off-beat) / HR(unheard
off-beat). Secondary: HR(heard on-beat) / HR(heard off-beat), HR(beat).

**Uncertainty.** Date jackknife 95% intervals (14 dates). 499 rotations of the other voices
within activity clusters, seed 20261222, carrying labels and beats with the rows.

**Forecast.** Leave one date out. Nats per start gained by adding heard on, off and no-beat
cues to the base that already holds both beats. No unheard cue enters.

## Gate

Without the new terms, reproduce T-737: 996 intervals, 959 starts, 262 with a heard onset,
135.90 expected, HR 2.538. Otherwise stop.

## Reading, in this order

1. **Evidence gap**: fewer than 15 heard off-beat starts expected at equal own time.
2. **Follows the sound**: HR(heard off-beat) has its jackknife lower bound above 1, rotation
   p ≤ 0.05 and stays above 1 without sw061b, **and** R has its lower bound above 1.
3. **Beat only**: HR(heard off-beat) has its upper bound below 1.5, **and** on-beat / off-beat
   has its lower bound above 1.
4. **Moves with A, direction open**: the first half of 2 holds and R's interval includes 1.
   A common beat is then not the whole story, and hearing is not established.
5. Otherwise **inconclusive**.

What would make H_sound fail: reading 3, or R at or below 1. What would make H_beat fail as a
full account: reading 2 or 4.

## Before scoring: simulated worlds

[`simulate.py`](simulate.py) keeps every real mark of A and every interval's start and limit,
draws B's start from the tag's own waiting times and plants one world at a time: no link,
H_sound at HR 2.5, H_beat at HR 2.5, and a joint shift. It reports how often each reading
appears. If a wrong reading appears in more than 10% of runs, amend this plan in a new commit
**before** the real score and say so.

## Attempts to break the result, fixed now

- Tolerance 0.3, 0.75 and 1.0 s instead of 0.5 s.
- Windows (0.2, 1] on both sides, which drop near-coincident marks.
- Only cues whose pulse interval differs from the wearer's by more than 0.1 ms, or is
  unknown, because an "other" coda near the wearer can be a misassigned wearer coda.
- Cues sharing a click with the wearer within 1 ms removed.
- Without sw061b, the tag with most starts. Without each repeatedly tagged whale.
- **Roles swapped**: does another voice start after an off-beat onset *of the wearer*? Its
  schedule is the best annotated. Recipients are then unidentified local roles, so this arm
  cannot decide the reading.

## Limits stated in advance

One recorder, no localisation. Labels are retrospective and other voices are partly
annotated: a missed coda of A shifts its period and can turn an on-beat onset into an
off-beat one, which blurs the two classes together. A third whale or a shared event could
move A and B off their beats at once. A positive result is about *when* a listener calls. It
is not evidence of meaning, intent or a change in movement.

---

## Amendment 1 · after the simulated worlds, before the real score

No real statistic beyond the gate had been computed. Four changes.

1. **Gate.** The parent keeps **1,002** intervals. I had copied 996 from an older page
   (T-465). The interval table here equals the parent's own code on all 1,002, line by line.
2. **`beat`.** Every projection from any earlier start of A counts, not only the latest. If A
   starts early, the moment it should have started still counts as its beat.
3. **Reading 3 could not see a beat.** With the beat planted exactly as projected, the
   reading "beat only" appeared in 5.5% of 400 runs, because the `beat` covariate absorbs it.
   It now requires HR(heard off-beat) upper bound below 1.5 **and HR(beat) lower bound above
   1**. That finds the planted beat in 71% of 300 runs.
4. **Two readings claimed too much.**
   - *Moves with A* also appears in 58% of runs when the beat is real but A's last two
     intervals only half reveal it. It therefore does **not** exclude a common beat. Only
     *follows the sound* does.
   - The wearer's own loud coda may hide some onsets of A just after B starts. That lowers
     the unheard side alone. Hiding 30% of them turns a joint shift into *follows the sound*
     in 34% of runs. So *follows the sound* now needs the lower bound of R above
     1 / (1 − 0.3) = 1.43. A lower bound between 1 and 1.43 reads **follows the sound,
     masking open**.

Share of 300 runs per world, planted hazard ratio 2.5, **before** change 4 split the first
column ([full output](results/simulated.txt)). The rotation p is not simulated.

| Planted world | Follows the sound | Moves with A | Beat only | Inconclusive |
| --- | ---: | ---: | ---: | ---: |
| No link | 1.7% | 3.3% | 3.3% | 91.7% |
| **Sound** | **96.0%** | 3.7% | 0 | 0.3% |
| Sound, only 0.2–1 s after | 92.3% | 6.3% | 0 | 1.3% |
| **Beat, as projected** | 3.0% | 2.7% | **71.3%** | 23.0% |
| Beat, half hidden | 7.0% | 58.3% | 3.0% | 31.7% |
| Joint shift | 5.7% | 73.0% | 0.3% | 21.0% |
| Joint shift, 30% masked | **34.3%** | 35.3% | 2.0% | 28.3% |
