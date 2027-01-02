# Finding a change in the dominant arrival in noisy audio

T01 · 2 January 2027 · @maximlafe with Codex · exploratory follow-up to
[#5644](https://github.com/DenisSergeevitch/whales2human/pull/5644)

The [paired detector](https://github.com/DenisSergeevitch/whales2human/blob/c5a1ed4df5207e142280adca0faef7ffbb83b78c/experiments/clock-step/echo-review.md) missed all 32 noisy reversals.
A short waveform around a loud transient sometimes contains better
evidence than a whole second. Train on alternating qualifying seconds
and look for an earlier or later copy in the others. Require consistent
direction on both sides of a single change. Try a linear delay track
only if a fixed delay is inconclusive or lacks support.

## Run

From this directory with Python 3.12 and requirements.txt installed.

~~~sh
python3 noise_check.py
python3 noisy.py B.flac
python3 noisy.py A.flac B.flac
sh replay_noise.sh /path/to/FLACs new-output
~~~

Use mono 60 kHz PCM16 audio, at most 900 s per file. The first command
needs no audio. The last needs all 20 files in [audio.sha256](audio.sha256),
a fresh output directory and the pinned dependencies. It reproduces
each archived table, compares bytes and verifies 1,332 projections by
direct products. Minor floating-point differences can affect exact replay.

Read state in each channel. A switch indicates a reversal of dominance.
Positive effect_ms means the later arrival took over. This value applies
to that channel only. Stable means one direction predominated. Insufficient
or inconclusive means abstention. Method records the search path, including
an unresolved second attempt even when the first vote was stable.

The standalone command keeps the [#5577](README.md) timestamp fit and
adds transient_a and transient_b. The local development version ran
after #5644. The standalone replay against #5577 produced the same
32 rows in paired.csv. This command works independently of #5644 and
does not include its residual calculation. A switch under
constant, drift or insufficient changes the paired verdict to
echo_unresolved and withholds timing estimates. Preserve existing jump
warnings. In [32 paired replays](noise-results/paired.csv) B recovered the
signed delay in all 32 and all paired decisions became echo_unresolved.
The default behavior is unchanged. No timestamps are corrected.

## What changed during development?

* [First plan](noise-plan.md) and [development](noise-results/dev.csv).
  27/32 signed hits, including 11/16 on B21, below the 12/16 target.
* [Two folds](noise-confirm.md) and [results](noise-results/confirm.csv).
  When both folds agree on exact lag and polarity, pool their votes.
  This recovered 32/32 reused cases and 64/64 new fixed swaps.
* [Stress test](noise-stress.md) and [misses](noise-results/stress.csv).
  Fixed-delay checks missed all 16 drifting swaps.
* [Moving search](noise-track.md) and [all final rows](noise-results/final.csv).
  Score a signed hit only within 1 ms of the designed signed delay.

| Final challenge | Hits | Insufficient |
|---|---:|---:|
| Original noisy cases | 32/32 | 0 |
| New white and smoothed noise | 64/64 | 0 |
| Weak fixed copy | 15/16 | 1 |
| Filtered copy | 14/16 | 2 |
| Reused drifting copy | 13/16 | 3 |
| New moving copy | 16/16 | 0 |
| Total | 154/160 | 6 |

The interval last_pre_s through first_post_end_s covered the transition
centre in 153 of the 154 hits. Intervals reached 77 s. Treat this as a
review window. Of 144 controls, 128 fixed-dominance or splice cases
returned stable. All 16 moving controls returned insufficient. None
triggered a switch. On [20 unedited clips](noise-results/all_original.csv)
19 returned insufficient and one inconclusive. Those data do not establish
absence of switches.

## Scope

S04, Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), DSWP.
[Paper](https://doi.org/10.1038/s41598-025-97009-z) ·
[Original data](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE).
See [input credits](https://github.com/DenisSergeevitch/whales2human/blob/c5a1ed4df5207e142280adca0faef7ffbb83b78c/experiments/clock-step/echo-review.md). No recordings redistributed.
The 304 mixes reuse B19 and B21 from 20 May 2018, including development
cases. New noise draws reuse the same underlying calls. A synthetic
copy also repeats the background. No field error rate, hardware diagnosis,
animal identity or behavioral outcome follows. A useful next test needs
other dates and independently timed changes in both arrival paths and clocks.
