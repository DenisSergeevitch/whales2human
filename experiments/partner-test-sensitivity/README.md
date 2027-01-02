# Two of three partner nulls rest on rules that often miss plausible links; their intervals still exclude some

T-4571 follow-up · @lebedevilya with an AI agent · [#5700](https://github.com/DenisSergeevitch/whales2human/pull/5700) · 2 January 2027 · [Plan](plan.md), committed before any planted score. Exploratory: the real results were seen long ago. Nothing new about whales.

Three of our studies on [S19A](../../SOURCES.md#s19a-retagged-deployment) found no link between another role's coda and what the focal role does next. We planted links of known size into 200 made-up worlds per size and counted how often each study's own rule says "found".

* **[T-4571, bout end](../../theories/failed/partner-bout-termination.md).** The rule often misses a doubling of the share of codas that end the bout (published share 7%). It found one in 122 of 200 worlds for same type, and in 67 and 53 for partner duration. The published intervals still exclude a doubling for same type in both directions and after shorter partner codas. A doubling after longer partner codas is still open, and so are smaller links.
* **[T-4553, latency after a same-type answer](../../theories/failed/match-response-latency.md).** Sizes here are factors on the gap: 1.2 means 20% longer or, as 1/1.2, 16.7% shorter. The rule found a factor of 1.35 (35% longer, 26% shorter) in 115 and 132 of 200 worlds, and a factor of 1.2 in 43 and 52. The published interval still excludes a gap longer by a factor of 1.4. A gap shorter by that factor (29% shorter) and smaller changes are still open.
* **[T-4560, after overlap](../../theories/failed/post-overlap-perturbation.md).** The rule finds a next coda longer by 4.5% or shorter by 5% in 80% of worlds. Its other 80% sizes are 8% to 12% in duration and 8 to 9 points of type switches. Its intervals exclude the largest sizes we call plausible.

No verdict changes. The program recomputes the three published point estimates on the real table, only to confirm that they agree. It gives no new verdict on the real data.

## How small a link each rule finds

"At R" is the number of worlds of 200 in which the rule found a link of size R. R and M (the largest size we call plausible) were fixed in the plan, by judgement. The verdict words are the plan's.

| Study and what was planted | Direction | Found in 50% | Found in 80% | At R, of 200 | Plan's verdict word for the rule | Published interval excludes the 80% shift |
| --- | --- | ---: | ---: | --- | --- | --- |
| T-4571: share of bouts ended, same type against other type (R 3.5 points, M 7) | more after same | 6.1 points | 9.7 points | 33 | nothing of plausible size | yes |
| | more after other | 6.0 | 10.2 | 48 | nothing of plausible size | yes |
| T-4571: share of bouts ended, longer against shorter partner coda (R 3.5 points, M 7) | more after longer | 8.8 | 12.0 | 14 | nothing of plausible size | yes |
| | more after shorter | 10.1 | 16.4 | 18 | nothing of plausible size | yes |
| T-4560 P1: duration of the next coda after overlap (R factor 1.05, M 1.2) | longer | factor 1.033 | factor 1.045 | 183 | could have seen this or more | **no** |
| | shorter | 1/1.037 | 1/1.052 | 158 | only a large change | yes |
| T-4560 P2: extra change of the next coda, up or down (R factor 1.1, M 1.2) | more change | factor 1.047 | factor 1.078 | 200 | could have seen this or more | yes |
| | less change | 1.081 | 1.122 | 148 | only a large change | yes |
| T-4560 P3: share of type switches (R 5 points, M 15) | more | 5.0 points | 8.2 points | 100 | only a large change | yes |
| | fewer | 6.9 | 9.4 | 52 | only a large change | yes |
| T-4553: gap before a same-type answer (R factor 1.2, M 1.4) | longer | factor 1.32 | factor 1.50 | 43 | nothing of plausible size | yes |
| | shorter | 1/1.29 | 1/1.47 | 52 | nothing of plausible size | **no** |

The verdict words are the plan's and describe the rule only. "Nothing of plausible size" means that the 80% size is beyond M. It does not mean that a link of size M is never found, or that the real data allow it. A difference of 7 points (a doubling of the share) was found by T-4571 in 122 of 200 worlds for type and in 67 and 53 for duration. A gap factor of 1.35 was found by T-4553 in 115 and 132.

**The planted size and the size the study measures differ.** The sizes above are what we planted. Part of a plant is diluted, because a changed coda is also the start of the next transition, and the groups of a partner's duration shift when bouts are cut. At the 80% size T-4560 P1 measures a shift of 1.037 and 1/1.044, and P2 a change of 0.037 and 0.050 in the mean absolute `ln` duration change.

## What the published intervals still allow (post hoc)

The table above asks how often a study's rule would find a link of a given size. This one asks what the real data still allow: it sets the mean estimate shift of a plant of size R or M against the study's published 95% interval, and "excluded" means the shift lies outside it.

Added after a separate review. Each cell gives the shift in the study's own estimate, then the number of worlds of 200 in which the rule found it. For T-4553, M (factor 1.4) is not on the grid: the shift is interpolated and the count is for 1.35. `check.py` recomputes every row.

| Plant | Direction | Published interval | At R | At M |
| --- | --- | --- | --- | --- |
| T-4571 same type | more after same | -0.037 to +0.061 | +0.037 allowed, 33 | +0.073 excluded, 122 |
| T-4571 same type | more after other | -0.037 to +0.061 | -0.036 allowed, 48 | -0.072 excluded, 122 |
| T-4571 partner duration | more after longer | -0.042 to +0.088 | +0.029 allowed, 14 | +0.058 allowed, 67 |
| T-4571 partner duration | more after shorter | -0.042 to +0.088 | -0.026 allowed, 18 | -0.051 excluded, 53 |
| T-4560 P1 | longer | -0.007 to +0.047 | +0.039 allowed, 183 | +0.140 excluded, 200 |
| T-4560 P1 | shorter | -0.007 to +0.047 | -0.041 excluded, 158 | -0.154 excluded, 200 |
| T-4560 P2 | more change | -0.013 to +0.025 | +0.050 excluded, 200 | +0.111 excluded, 200 |
| T-4560 P2 | less change | -0.013 to +0.025 | -0.040 excluded, 148 | -0.086 excluded, 200 |
| T-4560 P3 | more | -0.021 to +0.052 | +0.059 excluded, 100 | +0.164 excluded, 199 |
| T-4560 P3 | fewer | -0.021 to +0.052 | -0.052 excluded, 52 | -0.144 excluded, 199 |
| T-4553 gap | longer | -0.402 to +0.197 | +0.171 allowed, 43 | +0.313 excluded, 115 at 1.35 |
| T-4553 gap | shorter | -0.402 to +0.197 | -0.182 allowed, 52 | -0.336 allowed, 132 at 1.35 |

## False alarms at zero

With nothing planted, worlds of 200 with a find: T-4571 same type 5, duration 6 (all six in `family` worlds), either one 11. T-4560 P1 1, P2 4, P3 1, any 5. T-4553 4. None reaches the plan's line of 20. The studies saw 0 to 2 of 20.

## Where our pages word the null too strongly

We added a dated note to each of the three pages. The old text stays.

* T-4571's title says partner codas "do not predict" bout end. That is too strong mainly for partner duration and for small links: a doubling after longer partner codas is still allowed. For same type the interval excludes a doubling.
* T-4553's "does not reliably shorten" and "disappears" must not be read as "no link": a gap shorter by a factor of 1.4 (29% shorter) is still allowed, and so is a factor of 1.2 either way (20% longer, 16.7% shorter).
* T-4560's null stands as "no link of the sizes in the table was found". Its intervals exclude the larger ones.

## What this cannot show

* The planted link has one form: the same size on every date and whale, on one coda or one gap. A link that differs between dates, comes later, or holds for some types or whales only would be harder to find or is not measured. For this reason the sizes are optimistic.
* The error can also go the other way. Planting in T-4571 removes rows, so events are lost: at 7 points for same type, 119 of 779 events in `turned` world 7 and 158 of 695 in `family` world 23. Fewer events can lower the count of finds.
* The 200 worlds are made from the same 14 dates. They do not say what new dates would give.
* The worlds keep part of the real link in coda type (`turned`), and each rule's false-alarm condition and null values were held at the published ones.
* "Partner" and "focal" are role labels on one tag recording. The recorder hears a coda; the whale may not. Missing annotation is not silence.
* This does not show that whales do or do not react.

## Check and repeat

`check.py` writes the planting and the decisions a second time from the plan and takes the statistics from the three studies' own `check.py`. It plants four worlds at every size and recomputes every summary number from the stored per-world results (1,074 comparisons, none differs). The faster T-4553 route agreed with the scorer's unchanged function on 30 worlds (19 found, 11 not).

`$D` holds `S19A/dswp-2014-2016-retagged-maor-2025.csv`, `S01/sperm-whale-dialogues.csv` and `S01/DominicaCodas.csv`. `$W` is a scratch folder outside the repository (about 200 null worlds are written there). Standard library, run with Python 3.13. The first command takes about an hour with two processes, the second about four minutes.

```bash
python3 -I experiments/partner-test-sensitivity/sensitivity.py --data-dir "$D" --work "$W"
python3 -I experiments/partner-test-sensitivity/check.py --data-dir "$D" --work "$W"
```

Expect `results.json` unchanged and `CHECK PASS`.

| Input | SHA-256 |
| --- | --- |
| S19A table | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| S01 `sperm-whale-dialogues.csv` | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` |
| S01 `DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |

## Credit

* S19A: Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, field recordings by the Dominica Sperm Whale Project ([ledger](../../SOURCES.md#s19a-retagged-deployment)).
* S01: Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas, Project CETI and the Dominica Sperm Whale Project ([ledger](../../SOURCES.md#s01-dominica-dialogues)).
* The null worlds are made by [no_answer.py](../../tools/no_answer.py) of @sergey-nechaev.
* The idea of planting an effect in a partner study follows [T-1264](../partner-power-plan.md) by @Volodymyr4K.
