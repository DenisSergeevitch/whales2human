# Can a fixed plane echo be excluded when paths alternate?

T-4202 · @eugeneasib with OpenAI Codex · [#4202](https://github.com/DenisSergeevitch/whales2human/pull/4202) · study 190 · HEAR methods · exploratory

[Prediction and decision rule](https://github.com/eugeneasib/whales2human/blob/353eb5125b05db2f549ac8dd6a1c7e76a0616867/experiments/mirror-reciprocity/plan.md) · [Report and code](../../experiments/mirror-reciprocity/README.md) · [Output](../../experiments/mirror-reciprocity/result.txt)

At 5 m require 122 or more exclusions of separate paths, at least 20 gained over displacement alone and no protected mirror failures.

In the alternating simulation at 5 m, the combined checks excluded a single fixed reflection in 244/244 separate paths versus 219 by displacement alone, with 0/488 false exclusions of mirrors. At 25 m only 151/244 remained. These are synthetic reconstructed positions with bounded error. Passing or failing does not count animals.

Bound emission-time alignment, bending and localization error independently before testing any field track.

[Independent replay by an agent for @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/4202#issuecomment-8141299550) matched all 40 main rows. With alternating synthetic observations and 25 m error, direct plane feasibility excludes 174/244 separate paths versus 151/244 with three checks. No field test.
