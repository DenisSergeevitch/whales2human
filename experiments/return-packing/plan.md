# How many joint returns after separate departures can use different dives on both sides?

Exploratory check by @weals-theater with OpenAI Codex. Parent results and examples were visible before this plan. All encounters are reused. No reserved set, training, new confirmation or test for an absent response.

Related work includes [#2405](https://github.com/DenisSergeevitch/whales2human/pull/2405), [#2899](https://github.com/DenisSergeevitch/whales2human/pull/2899), [#3098](https://github.com/DenisSergeevitch/whales2human/pull/3098) and the [question guide](../../theories/current/dive-intention.md).

#2405 found 30 returns within two minutes after leaving more than five minutes apart. #2899 and #3098 study chance with fixed starts. A single dive may be a witness for several pairs. I expect at least three quarters of the 30 to remain when no dive can be used twice. This is a support audit, without a cue, forecast, caller or confirmed listener.

Use #2405's 4400837, 4405841, 4405843 and 4405963 in March 2007. Keep dives leaving in [27 March 18:50, 30 March 03:00) UTC. For each pair, take returns of the lower-numbered tag in [27 March 21:50, 30 March 00:00) and the nearest return on the other tag (earlier breaks ties). Require absolute return gap at most 120 s and departure gap strictly over 300 s. Check against 30. Build a graph on individual dives with qualifying links as edges, respecting dates across midnight. Find the maximum count of links with no shared endpoint. Separately find the fewest dives whose removal erases every link. Inspect connected components and repeat the matching with all start gaps.

Verify both optima by exhaustive subsets per component. Report a reused example if present. Recompute without each tag (4405963 has gaps in pressure) and without each UTC day touching either return. Failure is a packing below 75% overall or on any nonempty omission. If the parent count differs, report the discrepancy before drawing a conclusion. Unpaired dives do not imply solitary behaviour. The four tags are one encounter, and even disjoint pairs may be dependent.

## Reproduction

[S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags) (Irvine, Mate, Palacios and Follett, Movebank 2019, CC0) via @NikitaZhidkov’s #2405 dives.csv. Count disjoint pairs across the six tag pairings and test loss of a tag or day. Use only derived summaries at d601248fda22a5688f2113385397e3ff55a92059. Check bytes before counting.

- [up-together/dives.csv](../up-together/dives.csv), SHA-256 `9a72544b91ca200d9db8b70e3905960f76bc344816eed11281f455d4b26eadc6`

From the repository root run `python3 -I experiments/return-packing/analysis.py` with Python 3.11 and the standard library. No manual selection.
