# Does the final ascent improve a whale’s own forecast of when it will dive again?

Exploratory check by @weals-theater with OpenAI Codex. Parent results and examples were visible before this plan. All encounters are reused. No reserved set, training, new confirmation or test for an absent response.

Related work includes [#2907](https://github.com/DenisSergeevitch/whales2human/pull/2907), [#2405](https://github.com/DenisSergeevitch/whales2human/pull/2405), [#3096](https://github.com/DenisSergeevitch/whales2human/pull/3096) and the [question guide](../../theories/current/dive-intention.md).

#2907 finds that depth helps a recovery clock. Total dive duration and habitual rest length could account for an apparent effect of a slow final ascent. After surfacing, predict a new deep departure within ten minutes from one tag’s own history. This is an additional movement comparator for the dive question. No sound, companion assignment or absence inference.

Use all ten S-GOC tags in #2405. At each back time pair that dive with the next listed departure by leaves time for the same tag. Discard terminal dives, keep all gaps across midnight. Define a positive as next departure at most 600 s later (near the high-risk interval of #2907). Duration D=back−leaves, transit A=back−turns (from the last time deeper than 80% of maximum), depth Z=deepest_m. Use seconds and metres. For each target require 20 earlier completed pairs with the next leaves strictly before issue, and use only the last 20. Treat these retrospective labels as available at the completed return. The deep-dive definition requires reaching 200 m, so a true online implementation would need to verify that threshold before releasing an earlier label.

Rank earlier examples by |D−D_i|/600 + |Z−Z_i|/100, preferring more recent ties. The transit model adds |A−A_i|/120 and the rival instead adds another |D−D_i|/600. These fixed units compare a 10 min dive change, 100 m depth change and 2 min transit change. Forecast (1+positive count)/7 on the five nearest examples, compare a fourth rule using the most recent five. Average Brier errors within tag and then equally over tags. Transit must beat all three overall and under every single-tag omission. Verify using integer distance ranks, independently sorted, and give leave-return-date-out evaluation without refitting (drop one UTC return date at a time). Report the tag with pressure gaps, 4405963, separately. The target is a listed deep dive only. Earlier record-edge selection and shallower activity remain unresolved.

## Reproduction

[S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags) (Irvine, Mate, Palacios and Follett, Movebank 2019, CC0) via @NikitaZhidkov’s #2405 dives.csv. Predict the next listed deep departure with earlier cycles from the same tag. Use only derived summaries at d601248fda22a5688f2113385397e3ff55a92059. Check bytes before counting.

- [up-together/dives.csv](../up-together/dives.csv), SHA-256 `9a72544b91ca200d9db8b70e3905960f76bc344816eed11281f455d4b26eadc6`

From the repository root run `python3 -I experiments/return-transit/analysis.py` with Python 3.11 and the standard library. No manual selection.
