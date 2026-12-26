# T-2949 · An Ali-only spectral reference scores 52.6% across four two-whale scenes

**On H1 the equal-scene spectrum score (.526) trails the louder-click baseline (.535).**

## A reference containing only one name

The two Mauritius WAVs have scenes where Ali is the only focal track and scenes where both Ali and Daren have named tracks. Use Ali in scene 7 (66 eligible marks) to build a spectral reference for scenes 3 and 4. Reverse the recording direction with Ali in scenes 1 and 2 (97 marks) as reference for scenes 8 and 9. Background sound is possible. No Daren exemplar is used to fit a reference.

The [visual-position check](https://github.com/DenisSergeevitch/whales2human/pull/2948) uses earlier head positions. Here the similarity calculation uses a single channel without angle, call order or train length. The selection still uses the authors' timing, audiovisual labels and optical subset. It presupposes one click from each individual within a matched pair. There is no test of an unfamiliar third animal.

## Different scenes give different answers

Of 459 eligible marks in the four test scenes, 146 form 73 disjoint pairs at the .100 s cutoff. For each pair, which click has a normalized energy distribution across 12 frequency bands closer to Ali's reference? H1 gets **25/37, 7/15, 4/8 and 6/13** in scenes 3, 4, 8 and 9 respectively. That is 42/73 pooled, with more than half the pairs in scene 3.

Equal scene weights give 52.60% for spectrum, 43.30% for closeness to reference level and 53.53% for simply naming the louder click Ali. The ordering reverses with pooled H1 pairs (42 spectral wins against 38 louder-click wins out of 73) and with equal scene weights on H0 (.616 against .512). The two transfer directions yield 57.12% and 48.08% for spectrum. Dropping scene 3 lowers the remaining mean to 47.61%. The planned 75% threshold, above-half transfer in both directions and margins over both level controls fail.

At 50 and 200 ms the spectral means are 53.90% and 56.19%. Restricting the primary pairs to a level difference within 3 dB leaves only 28 pairs, all from scenes 3 and 4, and yields 56.25%. Repeating the primary comparison gives 55.04% on H2 and 61.62% on H0. The latter is a particularly weak basis for claiming independent recognition since H0 spectral patches contributed to the original clustering.

A change in beam angle, relative range or background can dominate spectral shape. Several marks can also inherit one attribution decision. The two files are from the same pair on May 4, 2023, so neither transfer direction establishes performance across encounters.

## Checks and limits

See the [source permission check](../../experiments/ali-one-reference/README.md#permission-check). External replay of the reference profiles remains pending.

A separate waveform implementation independently reconstructed all primary pairs, the scene wins, both level comparisons and channel sensitivity.

Use independent caller labels across days and match the two whales on beam direction and range.

[S130](../../SOURCES.md#s130-mauritius-sparring) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2949](https://github.com/DenisSergeevitch/whales2human/pull/2949). [Plan](../../experiments/ali-one-reference/plan.md) · [Replay and credits](../../experiments/ali-one-reference/README.md) · [Results](../../experiments/ali-one-reference/result.txt).
