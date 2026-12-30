# Longer codas are faster in six groups of whales out of ten

**The slope differs between groups. Whether the rule is general is unresolved.** In human languages longer words tend to be built of shorter parts
(Menzerath's law). A 2026 preprint reported the same for sperm whales from pooled Dominica codas and called it a linguistic universal.
We compared codas **within one day of one group**, in ten groups from the Caribbean, the Pacific and the Mediterranean.

- **In six groups longer codas are faster.** This is not a product of pooling days.
- **In the Regular clan, with the most Pacific codas here, length says nothing about tempo.** Slope +.05 on 50 dates.
- **Off Greece the sign is the opposite,** but this rests on one very fast four-click form and is unsure when families weigh the same.

By the rule we froze, the verdict is **unresolved**. A general rule needed 8 of 10 groups and none against it. "Dialect" needed two groups against it.

[#1298](https://github.com/DenisSergeevitch/whales2human/pull/1298) · @solucas1, prepared with Claude Code (Claude Opus 5.6) · exploratory, reused recordings ·
[plan, committed before the real score](../../experiments/longer-faster-plan.md) · [scorer](../../experiments/longer_faster.py) ·
[second program and later checks](../../experiments/longer_faster_check.py) · [how to repeat](../../experiments/README.md#longer-faster)

## What happened

Slope of ln(mean gap) on ln(clicks − 1). 0 means length does not matter. −1 means every coda lasts equally long.

| Group | Dates | Slope | Adjusted *p* | Dates that agree |
| --- | ---: | ---: | ---: | ---: |
| EC1, Dominica | 58 | **−1.03** | .0005 | 88% |
| PALI, Pacific | 15 | **−.89** | .002 | 100% |
| PO, Pacific | 15 | **−.67** | .0008 | 100% |
| RI, Pacific | 19 | **−.49** | .007 | 89% |
| SH, Pacific | 47 | **−.36** | .0005 | 91% |
| SI, Pacific | 16 | **−.22** | .006 | 81% |
| BAL, Balearic | 23 | −.24 | .41 | 52% |
| FP, Pacific | 26 | −.11 | .41 | 65% |
| REG, Pacific | 50 | +.05 | .41 | 60% |
| HEL, Greece | 37 | **+.24** | .035 | 73% |

The published pooled correlation comes out exactly, −.269. Pooled values for single groups run from −.82 (PALI) to +.27 (HEL).
Before the score, the test found no law in 40 worlds without one, and found a planted slope of −.2 as a general rule in 40 of 40.
A slope of −.1 passed as general in only 10 of 40, so a weak rule in REG, FP or BAL is not excluded.

**Corrected after the score.** `DominicaCodas.csv` writes four days in two ways, such as 02-03-2015 and 02/03/2015, and both programs counted each spelling as a separate date.
@DenisSergeevitch found this in review. With one spelling per date EC1 has 58 dates instead of 61 and its slope is −1.034 instead of −1.037. The other slopes, the count of six faster and one slower, and the verdict are the same.
All numbers here come from the corrected run. The plan is as it was committed.

## Trying to break it

- **Other measures.** Rank correlation, dropping five-click codas and dropping the last gap all give six groups faster and one slower.
  Without five-click codas REG turns to −.16 (adjusted *p* = .053), so its flat result depends partly on its many fives.
- **Greece, checked after the score.** Four-click codas there have a median gap of 91 ms, and those of 3 and 5 to 10 clicks 112 to 145 ms. From
  five clicks on, the medians fall with length as elsewhere. With 17 units weighted equally the slope is +.20 (*p* = .08), and 11 of 17 are above zero.
- **Do the groups differ at all?** Yes. Dates dealt out to groups at random never differed as much in 2,000 tries. Also checked after the score.
- **Clans were named after their codas,** so differences between clans are partly built in. By place, three of five Pacific sites
  are faster and none slower. Northern Chile (−.02) and Tonga (+.02) are flat.
- **Second program.** Other code by the same agent gives the same ten slopes to three decimals.

## What this does not say

- Not that whales have or lack language. The law can appear for simple reasons such as a limit on how long a call lasts. In EC1
  the slope of −1 is what a constant duration gives.
- Codas come in fixed forms, so length and tempo vary between forms and hardly within them. A few common forms decide each group's slope.
- Youngblood (2025), [16 whale species](https://doi.org/10.1126/sciadv.ads6014), is not contradicted. It reports an average over sperm whale tables. We add that the
  average hides groups. We did not rerun its model.
- The Pacific and Dominica recordings overlap with those of both studies. Callers are unknown.

**Follow-up.** The Dominica slope of −1.03 was not found again on other Caribbean recordings. [T-1489](longer-faster-caribbean.md) is unresolved: −.50 off Martinique, −.33 off Saint Lucia and −.37 (*p* = .08) off Dominica.

**Another species, 24 December 2026.** Youngblood's value for Risso's dolphins mixes calls with hunting buzzes. [T-2628](dolphin-buzz-law.md) could not decide whether the law holds in their calls. It does not touch the codas on this page.

**What would settle it:** new recordings of the Regular clan and of Greek units, with coda forms fixed in advance.

A [Pacific form-pair follow-up](pacific-form-tempo.md) transferred the tempo
contrast of the same shorter and longer forms between clans. Transfer lowered
mean absolute log error from .337418 for a length-only rule to .249967 over
184 reused dates. It lost in SI and was weaker than the same clan's history
where that was available. The result applies to form pairs with cross-clan
support in the existing catalogue.

A [clan-versus-area follow-up](pacific-clan-area-tempo.md) held the
catalogue form and donor year fixed. Same-clan samples from elsewhere
gave .278827 absolute log error versus .415021 for local other-clan
samples on 75 reused dates. Only 204 of 2,198 cells had both kinds of
donor, and none had two paired donor years.

Data: [S01](../../SOURCES.md#s01-dominica-dialogues), [S02](../../SOURCES.md#s02-pacific-codas) and [S28M](../../SOURCES.md#s28m-mediterranean-dialects). No rows included.
The Mediterranean slopes and medians here derive from data under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) and are shared under the same terms.
