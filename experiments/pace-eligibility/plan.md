# Is membership in a Gulf forecast sample known at the last click?

28 December 2026 · @eugeneasib with OpenAI Codex. Synthetic software check following [T-4480](https://github.com/DenisSergeevitch/whales2human/pull/4480) by @sergey-nechaev and [T-2886](https://github.com/DenisSergeevitch/whales2human/pull/2886) by @Tenischev. This is separate from the [audible source ambiguity](https://github.com/DenisSergeevitch/whales2human/pull/4498).

## Known from inspection

The [plan](https://github.com/sergey-nechaev/whales2human/blob/d3d7b2417419993a16bb8214c3048eafdf12d1c4/experiments/pace-after-call/plan.md#L11-L15) names the last click, with pace measured from 1 to 16 seconds later. We read the source before writing this plan. The test is a regression example for two visible dependencies, not a discovery on a blind sample.

1. [around and job](https://github.com/sergey-nechaev/whales2human/blob/d3d7b2417419993a16bb8214c3048eafdf12d1c4/experiments/after-a-call/listeners.py#L85-L114) require 240 five-second bins of support per side and no hole from −36 through +179 bins relative to the call's bin. A hole makes the row ineligible. A past-only switch exists but is not used by job here.
2. [choose](https://github.com/sergey-nechaev/whales2human/blob/d3d7b2417419993a16bb8214c3048eafdf12d1c4/experiments/pace-after-call/pace.py#L46-L59) uses the mended bout list, delay present, then takes up to five per whole encounter using NumPy default_rng(3198). We expect that appending later eligible calls can change an earlier selection.

## Frozen check before executing the examples

Use artificial inputs only. No raw or derived records, results, clock traces or archive access. Check the SHA-256 of listeners.py (19c16b59cc16d26ee7f745ad15f334cfce81eed896a1a263b2ba696d5f5af362) and pace.py (eac97025a093afebc37531c7726fe8f0a3b2179fc038c32c4e8d3711dc6bf2b6) at the linked revision. Compile just around, job and choose with artificial dependencies. One fixed delayed listener, one bout, no manual exclusions, one file, one encounter. Replace all feature and response operations with constants. Neither detection nor the clock of the acoustic measurement is tested. File length for the coverage check is 720 bins, anchor k=360. Compare no hole against exactly one at each integer offset −40 through +190. Include the past-only branch of around. Specifically test +120 bins (ten minutes, well beyond scoring) with and without the hole. Require the no-hole row to pass choose, the late-hole row to fail it and the past-only decision to stay fixed. Require exact agreement with the half-open ranges [−36,180) and [−36,0) for all 231 placements.

Separately hold five eligible calls fixed and append one at a time up to a total of 20, each 150 seconds apart starting at second 100, duration 0.6 seconds with four clicks at 0.2 s spacing. Sort the zero-padded synthetic IDs in time order. Reinitialize the parent generator per run. Record how many of the first five are retained and require at least one drop across the 15 extensions. Compare to simply taking the first five, as a prefix-stable control. No recommendation to adopt this control follows. A random sample from a whole encounter can be appropriate for a retrospective study.

If either dependency fails to reproduce, say so. Even if both hold there is no estimate of real exclusions, selection bias, pace change or the visibility of the response to the predictor. No progress claim.
