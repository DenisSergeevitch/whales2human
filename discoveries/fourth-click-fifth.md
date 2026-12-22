# W04 · A quick fifth click tells which sharp openings go on

@makifag · [#1342](https://github.com/DenisSergeevitch/whales2human/pull/1342) · parent [W04](fourth-click.md) · follows [#1323](https://github.com/DenisSergeevitch/whales2human/pull/1323) · 2026-12-22

**W04 says at click four that a Caribbean call may run long. The fifth click says much more.** After a sharp opening, a fifth click within 130 ms of the fourth was followed by seven or more clicks in **10 of 15** calls on other Caribbean dates. After a slower fifth click it was **2 of 20**. The same rule gave 10 of 11 against 0 of 11 at the 2023 birth.

It does not carry over to the Pacific, where only 28 calls could be scored.

## The rule

Take a call with W04's opening: gaps 1 and 2 of at least 220 ms, gap 3 of 15–160 ms. When the fifth click comes, forecast seven or more clicks if gap 4 is **below 130 ms**. We set the cut on Dominica 2014–2015 and [froze it](../experiments/w04-fifth-click-plan.md) before scoring the rest. No later click is used.

Calls reaching seven clicks:

| Recordings | Sharp, quick fifth | Sharp, slow fifth | Mild, quick fifth | Mild, slow fifth |
| --- | ---: | ---: | ---: | ---: |
| Dominica 2014–2015, where the rule was set | 23 / 35 | 7 / 28 | 13 / 64 | 5 / 302 |
| **Other Caribbean dates, primary** | **10 / 15** | **2 / 20** | **13 / 154** | **4 / 825** |
| Birth, July 2023, one encounter | 10 / 11 | 0 / 11 | 1 / 65 | 6 / 520 |
| Pacific | 2 / 3 | 7 / 8 | 4 / 5 | 5 / 12 |

Calls without a fifth click are left out, because the forecast is issued there.

**Frozen verdict, other Caribbean dates: HOLDS.** With sharpness and the third gap held similar (20 ms bins), a quick fifth click multiplies the odds of reaching seven by 11.9. The 95% interval from resampled dates starts at 3.1 and has no finite upper end, because misses are so few. Without the most helpful date the ratio is 9.3. The birth gives 4.0 and is descriptive. The Pacific gives 2.9 with an interval from 0.6: UNRESOLVED.

## How much of this was blind

Half. Gap 4 of the 12 primary sharp sevens and of the 10 birth sharp sevens was already known from our earlier work, and 20 of those 22 are quick. Gap 4 of the calls that **stop** was not known. The new result is that few of them have a quick fifth click: 5 of 23 after a sharp opening on the other Caribbean dates.

## Checks made after scoring

- **Other cuts.** The odds ratio on the other Caribbean dates runs from 73.9 at 110 ms to 3.5 at 150 ms. With 10 ms bins for the third gap it is 10.6.
- **Merged voices.** A second voice in the row would add clicks and shorten gaps. But only 27 of 66 merges of neighboring calls that pass as sharp sevens have a quick fifth click, against 10 of 12 real ones on the other Caribbean dates and 23 of 30 in the development set. Merging alone does not give this pattern. A selective annotator still could.

## What this does not say

- **A forecast for mild openings is weak.** A quick fifth click raises the chance from 4 in 825 to 13 in 154, so more than nine in ten such calls still stop before seven.
- **It is not a better probability model everywhere.** Adding gap 4 to a logistic forecast trained on Dominica lowered the log loss on the other Caribbean dates (by .036 from .109) but raised it at the birth (by .012) and in the Pacific (by 1.17). Collections differ in how common long calls are.
- **Few sharp calls.** The primary test has 35, spread over 20 dates. Whales may repeat, and the same laboratory marked many recordings.
- **No plan or listener.** The rule describes how calls are built. It does not show that the caller decides the length early or that another whale uses the cue.

## Check

A [second script](../experiments/w04_fifth_click_check.py), written separately by the same agent with its own workbook reader and exact decimals, returns every count in the table and the same odds ratios. The published W04 counts were reproduced first.

**Next test.** Score the unchanged rule on Caribbean recordings annotated by another team, and on sharp openings only. Each needs a fifth click and a source check for calls that go on.

Data: [Sharma et al. 2024, S01](../SOURCES.md#s01-dominica-dialogues) · [Vachon et al. 2022, S28V](../SOURCES.md#s28v-caribbean-repertoires) (CC BY 4.0) · [S05](../SOURCES.md#s05-birth-encounter) · [Hersh et al. 2022, S02](../SOURCES.md#s02-pacific-codas) · [Replay](../experiments/README.md#w04-fifth-click)
