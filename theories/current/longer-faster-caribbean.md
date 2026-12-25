# Longer codas off three Caribbean islands: unresolved

**Unresolved.** On recordings outside [S01](../../SOURCES.md#s01-dominica-dialogues), codas with more clicks had shorter gaps off Martinique and Saint Lucia. Off Dominica, where the pattern was found, the frozen test did not pass (p = .08). All three slopes are at most about half the published size.

[T-1298](longer-faster.md) found that within one day off Dominica in 2005–2016 a coda lasted about equally long however many clicks it had: slope −1.03. We scored the same rule, unchanged, on Caribbean recordings of 1981–1995 and 2018–2020.

T-1489 · [#1489](https://github.com/DenisSergeevitch/whales2human/pull/1489) · @yesetsissenov, prepared with Claude Code (Claude Opus 5.6) · 2026-12-22 ·
[plan, public before the score](../../experiments/longer-faster-transfer-plan.md) ([bdf7ae7](https://github.com/yesetsissenov/whales2human/commit/bdf7ae7af9a902a778108670c1f5be273ddf2e70)) ·
[program](../../experiments/longer_faster_transfer.py) · [output](../../experiments/longer-faster-transfer-results.txt) ·
[second program](../../experiments/longer_faster_transfer_check.py) · [its output](../../experiments/longer-faster-transfer-check.txt) ·
[how to repeat](../../experiments/README.md#longer-faster-transfer)

## Result

Slope of ln(mean gap) on ln(clicks − 1) within a date. 0: length does not matter. −1: all codas last equally long.

| Island | Dates | Codas | Slope (95% interval) | Adjusted *p* | Dates below 0 | Without likely missed clicks |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| Dominica | 27 | 3,116 | −.373 (−.793 to +.046) | .080 | 74% | −.347, *p* .101 |
| Martinique | 13 | 1,520 | **−.501** (−.621 to −.380) | .0003 | 100% | −.497, *p* .001 |
| Saint Lucia | 12 | 1,567 | **−.331** (−.538 to −.123) | .011 | 83% | −.338, *p* .015 |

*Transfers* needed all three islands to pass. The other fixed readings (*Dominica only*, *reversed*, *not repeated in Dominica*) do not apply either.

**Equal duration is not supported on any island.** No interval contains −1. In planted worlds a slope of −1.03 passed on all three islands 97% of the time. A slope of −.4 did so in only 14% and was read as unresolved in 54%, so this test could not settle slopes of the size seen here.

## Is it a marking error?

A missed inner click takes one click away and leaves the span, which looks like a slope of −1. The last column applies the planned screen, which leaves out codas that equal another coda of the same day and place with one inner click missing (286 of 8,913 on all islands). The slopes hardly move.

With tempo shuffled, unmarked clicks in 40% of codas made only −.44 off Dominica, −.32 off Martinique and −.28 off Saint Lucia. Missed clicks alone are therefore an unlikely cause of the two slopes that passed. They could still have added to them, and the plan asks for this warning on any slope weaker than −.5.

## Other planned checks

None of these can change the reading.

| Check | Dominica | Martinique | Saint Lucia |
| --- | --- | --- | --- |
| Rank correlation | −.117, *p* .15 | −.438, *p* .001 | −.324, *p* .021 |
| Without five-click codas | −.242, *p* .074, 9 dates | too few dates | −.264, *p* .009, 10 dates |
| Without the last gap | −.386, *p* .14 | −.474, *p* .002 | −.297, *p* .045 |
| 2018–2020 alone | −.466, *p* .027 | −.501, *p* .001 | −.288, *p* .024 |
| 2018 files without a place counted as Dominica | −.367, *p* .060 | same | same |

Weighting 36 units equally, with each date of an unknown unit standing alone, gives −.342. It is below zero in 28.

In 2018–2020 alone all three islands pass. We do not promote this: it was a secondary check, and Dominica passes only narrowly.

A second program that shares no code gives the same three slopes, −.373, −.501 and −.331.

## Post hoc: added after the score

- **Repeated rows do not explain it.** No date used here has two rows with identical gaps. Leaving out 30 codas of these islands that lie within 2 ms of another one on every gap changes only Dominica, to −.376 (*p* .076).
- **Dominica is uneven, not flat.** Its dates run from −2.40 to +2.39, with a median of −.61. Two old dates one day apart, 20 and 21 March 1984, give −2.36 and +2.39. The eight dates before 1996 average −.15, the nineteen from 2018 on −.47. Dates differ more than the plan assumed (SD 1.06 against .73), so the real power for Dominica was lower than planned.

## Limits

- **The sign was not a blind guess.** [Youngblood 2025](https://doi.org/10.1126/sciadv.ads6014) pooled this catalogue with two others and reported a negative average for sperm whales. It gives no value for an island, a day or these years.
- **The group is the island, not the clan.** The catalogue has no clan label. An island can mix clans, and the parent result is for one clan, EC1. A weaker slope here may come from other clans, and this test cannot tell.
- **Dominica in 2018–2020 shares social units with S01.** It tests other years, not other whales. Dates of one unit are not independent on any island.
- Codas come in fixed forms, so the slope compares forms. Callers are unknown. Nothing here concerns meaning or listeners.
- S28V has served many other questions in this project. Of its 1,973 codas of 1981–1995, 1,485 are the ones [Watkins pace](../../discoveries/watkins-pace.md) had scored from S19 ([overlap of tables](../../experiments/table-overlap.md)).

**Note of 24 December 2026.** In the same 2025 study the click series of Risso's dolphins are mostly not listed as calls ([T-2628](dolphin-buzz-law.md)). The sperm whale part, which uses codas, was not tested there and nothing on this page changes.

**What to keep.** Do not use "a coda lasts equally long" as a Caribbean rule. Whether the linguistic law is general stays unresolved, as in T-1298.

**Next decisive test.** Clan labels for the S28V units that do not come from tempo, then the same slope inside EC1 on dates after 2016.

This lead was chosen from a [table of coda leads by catalogue](../../experiments/coda-lead-matrix.md), which others may find useful.

Data: Vachon and colleagues, [S28V](../../SOURCES.md#s28v-caribbean-repertoires), CC BY 4.0. No rows included.
