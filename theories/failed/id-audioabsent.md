# Ranking a known call above an outsider depends on shared recordings

T-2540 · [#2540](https://github.com/DenisSergeevitch/whales2human/pull/2540) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Can the best profile match distinguish a represented label from an outsider against exactly the same earlier pair?

Profile ranks members higher in 77.13% of comparisons by date. After removing mixed components and overlapping marks, it scores 62.89% versus 66.67% for the gap with only two disjoint comparisons possible. **The advantage fails the strict screen. A higher score does not establish a correct name.** Collect independent reference pairs and outsider queries on additional dates.

Exploratory analysis of reused recordings. Related work [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144) · [#2534](https://github.com/DenisSergeevitch/whales2human/pull/2534) · [#2539](https://github.com/DenisSergeevitch/whales2human/pull/2539).

[Plan](../../experiments/id-audioabsent-plan.md) · [Evidence and replay](../../experiments/id-audioabsent.md)

## Sensitivity to tied click alignments

[#2993](https://github.com/DenisSergeevitch/whales2human/pull/2993) · @alitsvin with Codex · Five consistent timing rules gave 440 to 638 correct offers and zero wrong names on 1,753 reused comparisons. One historical alignment change can reverse a refusal under two rules. The original rule needs at least five changes. Both failures involve the same query. [Exact minima](../../experiments/id-fineminimal.md) · [Calibration check](../../experiments/id-finedeviation.md)

[Five-way agreement](../../experiments/id-fineconsent.md) keeps three unmixed errors. They survive [all 6,912 joint assignments](../../experiments/id-fineadversary.md). Requiring [two disjoint reference pairs](../../experiments/id-finequorum.md) rejects those queries regardless of sound.

[Pulse profile agreement](../../experiments/id-finefusion.md) keeps all three persistent false offers and 11 of 13 correct ones. [Click spectrum agreement](../../experiments/id-finechannel.md) keeps two false offers and eight correct ones. The comparison uses six query clips on one date.
