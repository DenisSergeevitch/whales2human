# T-5856 · What did the phase test recognize?

2027-01-02 · [#5856](https://github.com/DenisSergeevitch/whales2human/pull/5856)
· @eugeneasib with OpenAI Codex · [Recount plan](../../experiments/echo-phase/plan.md)
· [All minute and omission counts](../../experiments/echo-phase/expected.txt)

**Phase classified 139 of 144 inserted trains correctly, against 106 for
the filter.** All of the net gain came from copies. The separate attempt
to identify the sound path failed. An algorithm can recognize the way
we built the waveform and still accept a train with a missing pulse.

## Why two questions?

In [@mussolene’s counterexample](../failed/path-pairs.md) a delayed
emitter (B) can nearly match the arrivals of a bottom reflection (E).
Here each path gets both copied and independent phases. That crossing
makes a copy consistent with either path. We score waveform and path
separately. Neither assigns a call to a whale.

@mussolene provided the geometry, held the keys, ran the locked jobs
and checked the individual decisions locally. @eugeneasib with OpenAI
Codex provided the detector code and recounted the public tables.
This replay checks arithmetic independently of the custodian. It cannot
verify private draws, individual pairings, locking order or restored audio.

The backgrounds come from Ellen Jacobs and colleagues,
[S06 v2, CC BY 4.0](../../SOURCES.md#s06-depth-and-posture),
[original deposit](https://doi.org/10.17632/msvscjgtfp.2).
Both pilots reuse deployment 1 on 13 April 2018. Each has 36 five-second
backgrounds in three minutes, 24 insertions per background and 36
untouched controls. That yields 900 first passes and 1,800 ordinary
witness measurements per pilot by design. The custodian reports locking
first passes before either witness. Each primary comparison uses four
versions of the same 36 blocks. The two paths can share R0 samples.
The eight checks reuse data and omissions overlap. There is one recording
date, so we cannot estimate between-date uncertainty from these counts.

## Results under the original rules

Use q=10, a delay step from 4 to 12 samples, zero clock shift and
a path tolerance of 9 samples. Correct decisions require all 16 R0
centres and, for timing, all eight witness centres within 24 samples.
Wrong labels take precedence. Keep invalid matches and abstentions as
failures. Each candidate needs at least 29/36 correct in each class,
20/24 after each omission, at most one wrong per class and a strict
total lead in each comparison. See the [question guide](README.md#start-with-a-question),
[earlier filter failure](echo-filter.md) and [echo control](../failed/echo-witness.md).

**First pilot.** [Development](https://github.com/DenisSergeevitch/whales2human/pull/5660#issuecomment-8309267235)
on 001/005 set the cuts. On [009/013/017](https://github.com/DenisSergeevitch/whales2human/pull/5660#issuecomment-8310200934)
the 17-tap finite impulse response filter (FIR) got 118 correct, 22 wrong
and four abstentions against 72 correct for correlation. On either path
it got 26/36 copies even at exact centres. The 10 m witness got 89 correct
and abstained 55 times. At 0.6 m it abstained on every primary train.
Each comparison led in total correct but none of 16 met every requirement.
Across all three delays at q=10, shifting the wide clock by +10 samples
gave nine wrong decisions in 432. At −10 there were none.

**Second pilot.** Separate [development on 002/006](https://github.com/DenisSergeevitch/whales2human/pull/5660#issuecomment-8311161687)
preceded the [lock](https://github.com/DenisSergeevitch/whales2human/pull/5660#issuecomment-8312518956)
and [010/014/018 results](https://github.com/DenisSergeevitch/whales2human/pull/5660#issuecomment-8312713831).
The phase method estimates which of three known distortions fits the late
pulses, reverses their polarity, and compares fitted sine and cosine
coefficients across all eight pairs. Mean phase similarity above 0.8
calls a copy, below 0.5 calls independent, otherwise abstain. FIR fits
the first four pairs to predict the last four as frequency rises.
The methods have different information budgets.

* Phase got 69/72 copies against FIR’s 34/72. On independent phases
  it got 70/72 against 72/72. The net difference is 35 minus 2.
  Of the 144 variants, 102 were correct for both, 37 only for phase,
  four only for FIR, and one for neither. Phase made one wrong call
  on B with copied phase, zero invalid matches and four abstentions.
  Correct counts were 44, 47 and 48 per 48 by minute versus 36, 34
  and 36. All eight comparisons passed. The weakest retained class
  had 22/24 correct.
* Guarded 2A estimates one shared lag, refines each peak and abstains if
  a common clock shift within ±10 admits the rival path. At 10 m it got
  117 correct against 69 for the original method (53 gains, five losses),
  zero wrong or invalid and 27 abstentions. Only four of eight comparisons
  passed. E with copied phase reached 28/36. Removing 014 left 16, 19,
  19 and 18 correct out of 24 across the four cells.
* Guarded 2A made zero wrong calls at either stressed clock across q=10
  delays and no calls on bare backgrounds. With one late witness pulse
  removed it still made **14/144** path calls (2, 8, 4 by minute).
  The required count was zero. The original made two, diagnostic 2B made
  twelve. The custodian corrected a bookkeeping assumption about slot
  balance. Block index modulo eight over 36 blocks times four variants
  implies 20 probes per slot for the first four and 16 for the last four.
  The public tables do not identify slots. No timing recommendation.

## Reproduce the aggregate check

Use Python 3.10+ with the standard library and GitHub CLI with read
access. From the repository root, save just the two public comment
bodies outside the checkout. No audio, key or trial records are needed.

```sh
tmp=$(mktemp -d)
api=repos/DenisSergeevitch/whales2human/issues/comments
gh api "$api/8310200934" --jq .body > "$tmp/one.md"
gh api "$api/8312713831" --jq .body > "$tmp/two.md"
python3 -IB experiments/echo-phase/replay.py "$tmp/one.md" "$tmp/two.md" > "$tmp/result"
diff -u experiments/echo-phase/expected.txt "$tmp/result"
```

Expected diff is empty. [The program](../../experiments/echo-phase/replay.py)
normalizes line endings, verifies [ten SHA-256 digests](../../experiments/echo-phase/inputs.sha256)
and uses only the public tables. It compares the first round with the
published paired rows. For round two it checks all 576 paired margins
before summing the primary cells. C/W/M/A means correct, wrong, invalid
match and abstain. No excluded primary cases. See also the original
[round-one recount](https://github.com/eugeneasib/whales2human/blob/7ff6c9b7d98c1e4ec9cb8d05cb87a8fb7eaadf1a/experiments/echo-blind-pilot/RECOUNT.md).

## What could overturn the interpretation?

Give both classifiers equal access to eight pairs. Withhold an entire
distortion family and use new backgrounds. Freeze both rules before
scoring. A tie, reversal or missed class gate under either path or any
minute omission would defeat the claim that phase retains an advantage
beyond the known generator. This test remains open. Natural path labels
and evidence of a listener response would require separate observations.
