# Plan · Would our listener test detect a response we know happened?

Frozen before any outcome was computed. Owner: @siriusfreak. Agent: Claude Opus 5.5. Track ID: `[NEW]` until a PR number exists.

## Why

Most listener tests in this repository report no effect or an inconclusive one. Many use the same design: the listener's behaviour after a cue, against the listener's own rate at nearby moments. A run of nulls means little unless the design can detect a response that is known to exist, at the sample sizes we use (5–45 cues).

[Isojunno et al. (2016)](../SOURCES.md) exposed 12 tagged sperm whales off Norway to experimental sounds: 1–2 kHz and 6–7 kHz naval sonar, and playbacks of killer-whale sounds. They also ran **control exposures**: a ship approach without sonar, and a broadband noise playback. They found reduced foraging (fewer buzzes) during sonar and killer-whale sounds. Their per-minute behaviour series is public, so the stimulus times are known exactly. This is the positive control the repository lacks.

## Data

- `spermwhale_sonar_state_series.csv`, Dryad [doi:10.5061/dryad.241m4](https://doi.org/10.5061/dryad.241m4), CC0. The copy is from the Zenodo mirror, record 5014421: MD5 `a1373c1f66e75b8287e298f1e1e8eb6a` (matches Dryad), SHA-256 `a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797`.
- One row is one minute of one tag, with columns `tagid`, `sfromtot` (seconds), `buzz` (1 if any foraging buzz in that minute), `state` (1–6) and `experiment` (period label).
- Already seen: the column list and the value counts of `tagid`, `state`, `buzz`, `experiment` and the exposure indicators. No outcome around any exposure has been computed.

## Cue, outcome, comparison

- **Cue.** The first minute of each period labelled `SON 05`, `MFAS`, `LFAS`, `LFAS-DS` or `Killer whale sound PB` (**exposures**), or `Control approach` or `Noise control PB` (**controls**). A period begins where `experiment` changes to that label on the same tag, in consecutive minutes.
- **Eligible.** At least one buzz minute in the 5 minutes before the cue (the whale is foraging), and 10 minutes of following data on the same tag.
- **Outcome.** No buzz minute in the 10 minutes starting with the cue minute (foraging stops).
- **Base rate.** Every eligible minute on the same tag within ±120 minutes that is labelled `Baseline` and lies more than 10 minutes from any cue. `p_i` = the share of those minutes followed by 10 buzz-free minutes. At least 10 such minutes are required; otherwise abstain.
- **Score.** As in [#76](https://github.com/DenisSergeevitch/whales2human/pull/76): `O` = cues followed by a stop, `E` = Σ `p_i`, and the exact Poisson-binomial upper tail.

## Decision

**The positive control passes** if both hold:

- pooled exposures: `O/E ≥ 1.5` and tail p < 0.05;
- pooled controls: not both of `O/E ≥ 1.5` and p < 0.05.

**It fails** (the design cannot see a documented response at this resolution) if pooled exposures miss either threshold. **It is confounded** if the controls also pass.

**Calibration** (only if it passes). For n = 5, 10, 15, 20 and 30 cues, draw 2,000 subsets of the exposure cues with replacement (seed 0). Report the share that pass the same rule. This answers how many cues our tests need to see an effect of this size.

**Also report:**

- each exposure type separately;
- per-whale counts;
- every cue with its tag, minute, outcome and `p_i`;
- the same analysis with the outcome changed from "foraging stops" to "behavioural state changes within 10 minutes" (`state` differs from its value in the cue minute), as a secondary test.

## What this cannot show

Sonar and killer-whale sounds are loud, external stimuli. A coda from a companion is quieter and its meaning is unknown. Passing shows only that this design detects a strong, documented response at a given sample size. Failing would show that our null results say little about weak responses. One-minute bins are coarser than the 10 Hz data used in our tests.
