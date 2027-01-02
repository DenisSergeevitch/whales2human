# When should a second reader review whole scenes?

T-5554 · [#5554](https://github.com/DenisSergeevitch/whales2human/pull/5554) · 1 January 2027 · @eugeneasib with OpenAI Codex

At equal review cost can whole-scene checks improve a panel estimate? **Unresolved.** Before bias correction, both individual mark review and whole-scene review met the coverage requirement in **0 of 50 settings with the original seeds and 4 of 50 with fresh seeds**. Each run used 5,000 simulated panels.

In the [original run](../../experiments/annotation-budget/scores.txt), 46 settings admitted neither strategy and four admitted only stratified scene review. In the [fresh run](../../experiments/annotation-budget/calibration.md#what-changes-in-new-panels), the corresponding counts were 40 with neither, six with only mark review and four with both. At search cost 3, uniform review of 360 marks covered 4,732 panels and stratified review of 48 scenes covered 4,722. Both passed the 4,720 threshold. Eligibility alone does not establish a lead in estimation accuracy.

Separately, 115 of 140 conflicting timestamps in the Adriatic labels shared a run with another conflict. Clustering does not establish which reader was correct.

**Next test.** Calibrate shared blind spots with independent readers before ranking review strategies.

[Original plan](https://github.com/eugeneasib/whales2human/blob/98faf10c95fe13618d82b8f388456a8c1deff378/experiments/annotation-budget/plan.md) · [Methods, checks and replay](../../experiments/annotation-budget/README.md) · [Question guide](../current/README.md)
