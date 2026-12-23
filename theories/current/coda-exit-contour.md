# Inconclusive: only three paired coda-contour observations before a shallow exit

Owner @hey-dmitri with ChatGPT · exploratory T01/T02 follow-up · [PR #1039](https://github.com/DenisSergeevitch/whales2human/pull/1039) (coverage inconclusive). [Frozen plan](../../experiments/coda-exit-contour-plan.md), [plan commit](https://github.com/hey-dmitri/whales2human/commit/53b5203b7fe28b5e7530a0c33eee6cbc99ecdd43) preserved before joining the acoustic and pressure indexes.

**Only 3 of 85 suitable pressure-defined exit windows on seven development dates supplied a complete incoming role-2 coda prefix in both planned intervals. Two pairs cannot be checked on a second tag because S01 has only 061b on that date; the sole testable pair linked only its far call.** No model was fitted: the frozen minimum was 10 paired windows on four dates. This is an evidence/coverage result, not a negative prediction score or evidence that these other whales did not call.

## What we tested

Could a social coda's normalized fourth gap (fourth inter-click interval divided by median of first three) distinguish observed incoming calls immediately before a tagged animal crosses 10 m from calls earlier in the same visit, beyond tempo and previous marked activity? Earlier tempo and dive studies motivate separating relative shape from speed. Our directional prediction was a larger normalized fourth gap nearer the exit.

Use the published [pressure-defined review index](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/experiments/recipient/windows.csv) from [PR #2](https://github.com/DenisSergeevitch/whales2human/pull/2). Its selection code independently places windows from 90 s before a pressure-defined crossing to 120 s after it, merging overlaps. Restrict exact 210 s unmerged, non-tail windows; infer the indexed first 10 m crossing as start+90 s (end−120). Use only published one-tag-per-development-date views, leaving the six spent S01 dates and extra 2016 date unused. Choose latest complete first-five-click local role-2 prefix wholly within [−60,−35) s (far) and [−30,−5) s (near), rejecting any competing marked click within 2 ms and requiring the selected pair in the same REC. These are annotated arrivals, not proof of hearing; 10 m crossing does not equal movement initiation.

| Date | Unmerged non-tail windows | Far prefixes / conflicts | Near prefixes / conflicts | Both sides, same REC |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 10 | 0 / 0 | 0 / 0 | 0 |
| 2014-04-24 | 7 | 0 / 0 | 0 / 0 | 0 |
| 2014-04-29 | 11 | 0 / 0 | 0 / 0 | 0 |
| 2015-03-02 | 10 | 9 / 0 | 8 / 0 | 2 |
| 2015-03-19 | 13 | 0 / 0 | 0 / 0 | 0 |
| 2015-03-26 | 20 | 0 / 0 | 7 / 0 | 0 |
| 2015-03-31 | 14 | 7 / 1 | 6 / 2 | 1 |
| **Total** | **85** | **16 / 1** | **21 / 2** | **3** |

Of 134 indexed windows, 45 were out of scope and four of 89 development windows were merged or tail-flagged. Only three far windows and four near windows had eligible marks; three had both, all on two dates and same REC. This counts observed prefixes, not silence. For these three pairs:

| Pressure window | Far / near S01 row | Fifth click before crossing, seconds (far / near) | Fourth gap ratio, far / near | Both linked to same alternate focal tag? |
| --- | --- | --- | --- | --- |
| R035 | 781 / 793 | 35.235 / 9.715 | .54035 / .43764 | Not testable, one tag |
| R036 | 921 / 935 | 37.078 / 7.670 | .65823 / .49953 | Not testable, one tag |
| R087 | 2498 / 2507 | 37.106 / 11.629 | .54717 / .50019 | Far links to 090a; near lacks clean link |

All three ratios decreased rather than increased. These three observations cannot establish an opposite effect either. Cross-tag prefix-offset screening detected unique one-second modes on 078a/c (11 matches), 090a/b (188), 119a/b (74); Only the R087 pair could be tested (one clean far link, no clean near link); R035 and R036 are not testable, one tag. Thus no pair establishes both callers, but two are unavailable for the check rather than failed matches. The local role-2 label is not an independently established individual.
The index lacks sensor motion history and is conditioned on a known future pressure exit, so the intended classification is retrospective; a successful fit would not demonstrate a real-time recipient movement forecast or distinguish shared motion. The primary models are included for reproducibility but never fitted under the frozen requirement. Do not select different windows or widen the margins after seeing this result.

## Prior movement (post-plan review evidence)

[@abarsegov's frozen check and replay](https://github.com/abarsegov/whales2human/blob/33fb576bb7bc43a058ecbd37c5d8cb450051512f/experiments/contour-motion.md), added after our plan and results, compared median depth over adjacent 5 s intervals ending 1 s before the first near-cue click. The three net changes for rows 793, 935 and 2507 were +1.30, −0.98 and +2.01 m (positive deeper). The [maintainer's independent original-pressure check](https://github.com/DenisSergeevitch/whales2human/pull/1039#pullrequestreview-6453537919) gave +1.30, −0.95 and +2.03 m. Two of three were already moving deeper before the near cue. This is cited external review evidence, not a new sensor analysis by us; it strengthens the prior-movement rival and does not change the frozen support verdict or establish exact turn onset.

## Source and replay

S01 [Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas (2024)](https://doi.org/10.1038/s41467-024-47221-8), Project CETI / DSWP, exact pinned dialogue CSV; paper CC BY 4.0, link only. S06 [Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen (2024)](https://doi.org/10.1242/jeb.246442), original pressure and posture source, Mendeley v2 CC BY 4.0. **We used the derived pressure index, not the original sensor samples**, credit @astandrik and PR #2's pressure-only selection code, including its nonacoustic determination of crossings. Reuse the index from upstream commit 9fd51e07215717dc339d3bd649c5a0ab28373ac2, SHA-256 71ebb24a1c571dc862165ef97cfc51cf1e87cfc851c9f083cb22efc680253c2a. Raw inputs not bundled.

From repository root, Python 3.9.6 / NumPy 2.0.2 or equivalent:

```sh
D="$(mktemp -d)"
curl -fsSL "https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv" -o "$D/dialogues.csv"
curl -fsSL "https://raw.githubusercontent.com/DenisSergeevitch/whales2human/9fd51e07215717dc339d3bd649c5a0ab28373ac2/experiments/recipient/windows.csv" -o "$D/windows.csv"
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install numpy==2.0.2
"$D/env/bin/python" experiments/coda_exit_contour.py --dialogues "$D/dialogues.csv" --windows "$D/windows.csv" --events "$D/events.csv"
"$D/env/bin/python" experiments/coda_exit_contour_verify.py --dialogues "$D/dialogues.csv" --windows "$D/windows.csv" --events "$D/events.csv"
```

An independent Decimal-clock join and vectorized cross-tag gap comparison reconstructed all three pairs, full gate counts, cue ratios and source-link checks. No fit permitted by frozen support rule. No discovery or progress change.

**Next evidence needed:** new synchronized multi-whale recordings with verifiable caller identity and ear-level arrival, continuously measured depth and posture before social clicks, multiple independently observed exits and sufficient annotated calls close to and earlier in the same visits. The 85 existing index windows cannot answer this question; the exact-three support count is useful for planning but does not estimate an effect.
