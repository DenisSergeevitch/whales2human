# T03 · Do clicks continue past the annotated end of a W01 call?

@sgordeychuk · frozen plan · 2026-12-21 · [parent](../theories/current/endings.md) · follows [PR #107](https://github.com/DenisSergeevitch/whales2human/pull/107)

[W01](../discoveries/closing.md) forecasts at most two more clicks once a fast
call slows to a gap of 100 ms or more. [Moving the boundary](../theories/current/moved-boundary.md)
gave no verdict because every table check reuses the annotator's own cut. This
test listens past the cut instead.

The [WhAM release](../SOURCES.md#s07-wham-clips) cuts each Dominica coda with
about half a second of audio on either side. [T-133](../theories/failed/window-timing.md)
showed that the file duration minus one second recovers the marked span. So
every clip carries roughly 0.5 s of sound **after the annotated last click**.

**Rival explanations.** If annotators tend to end a call at the first long gap,
W01 earns its success from the cut. Then the same caller's clicks should go on
in the audio after a W01 forecast more often than after matched calls that did
not slow down. If the slowdown is a real ending, forecasts and peers should show
the same rate of continuation in the audio.

## What I have already seen

- All W01 outcomes on [S01](../SOURCES.md#s01-dominica-dialogues) and
  [S05](../SOURCES.md#s05-birth-encounter) from #107. WhAM clips come from the
  Dominica Sperm Whale Project and likely overlap S01 encounters. This is
  therefore a check of the annotation, **not a biological replication**.
- Feasibility counts on other audio, no W01 scores. [S04](../SOURCES.md#s04-may-recordings)
  holds only the 30 files already used (27 plus three overlapping views), with
  four W01 forecasts ([PR #7](https://github.com/DenisSergeevitch/whales2human/pull/7)).
  The 33 [S62R](../SOURCES.md#s62r-remote-codas) CETI22/23 sheets contain
  1,190 rows; only 6 have nine or more clicks, which is too few for W01.
- T-133 tables for clip formats and duplicate groups. I have not opened any
  WhAM audio before committing this page.

## Freeze the test

- **Data.** All 1,501 WAVs of S07 at revision `a2e5d6dd`, checked with the
  T-133 inventory digest. Keep the 1,028 duplicate-free representatives
  produced by `window_check.components` and drop the group containing 1301,
  as in T-133. Channel one only. Recording dates are not supplied; the native
  format (rate, channels) is the only grouping available.
- **Detector.** Band-pass 2–20 kHz, fourth-order Butterworth, zero phase.
  Noise σ is 1.4826 × the median absolute filtered sample. Peaks are local
  maxima of the absolute filtered signal at least 15 ms apart and at least 8σ.
- **Annotated span.** Nominal first click at 0.5 s, last at duration − 0.5 s.
  A clip qualifies only if a peak lies within ±2 ms of each anchor. Coda clicks
  are peaks inside the anchored span with amplitude ≥ 0.25 × the smaller anchor.
- **Forecasts and peers.** Apply `closing.opening` and the W01 trigger to the
  detected gaps unchanged. Peers come from the same native format and use the
  W01 matching rule: no 100 ms gap from click nine to the trigger, elapsed time
  within 100 ms, pace within 10 ms, the nearest three by `dt + 4·dp`.
- **Outcome, computed for every qualifying clip without knowing its role.**
  Look 30–400 ms after the last coda click, inside the file. A continuation is
  a peak there with amplitude ≥ 0.25 × the median of the last three coda clicks
  and absolute normalized correlation ≥ 0.70 with at least two of the last five
  coda clicks, on 2 ms snippets centred on each peak.
- **Score.** For each matched forecast compare its continuation indicator with
  the mean of its peers'. Report O − E in total and per forecast, with a
  2,000-draw bootstrap over forecasts (seed 107).

## Decision

- **Too few.** Fewer than 20 matched forecasts: no verdict.
- **Controls must pass first.** *Recovery*: move the end two clicks earlier in
  every qualifying clip with at least five coda clicks; the outcome rule must
  find a continuation in at least 80%. *Decoy*: apply the same rule to the window
  30–400 ms before the first coda click, mirrored; continuation must appear in
  under 30% of qualifying clips. A failed control means no verdict.
- **The cut explains W01** if O − E per forecast ≥ +0.10 and the bootstrap 95%
  interval excludes zero.
- **Annotation cut disfavoured** if O − E per forecast ≤ +0.05 and the upper
  95% bound is below +0.10.
- Otherwise **inconclusive**.

Sensitivity, reported but not used for the verdict: thresholds 0.60 and 0.80;
requiring two continuation peaks; each native format left out; on stereo files,
continuations whose inter-channel lag lies within 0.1 ms of the median lag of
the last three coda clicks.

## Limits

One receiver per file, so a continuation may come from another whale with a
similar click, from an echo or from multipath. Clip selection by the WhAM
authors is unknown and the half-second padding may vary by format; the anchor
rule drops clips where it fails. Missing peaks never establish silence. No
listener is identified and no claim about hearing follows.

```sh
python3 -I experiments/blind_endings.py "$D"
```
