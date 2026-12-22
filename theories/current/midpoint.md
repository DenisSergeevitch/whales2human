# T-672 · Does another role mark the middle of a double interval?

[#672](https://github.com/DenisSergeevitch/whales2human/pull/672) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Plan e1e7345](https://github.com/weals-theater/whales2human/blob/e1e7345a9d56aae99de9ebea91336caf50f48765/experiments/midpoint-plan.md) · [Replay](../../experiments/README.md#double-interval-midpoints)

**Inconclusive.** The only two qualifying double gaps came from one receiver on 2 March 2015. Neither had a competing mark at the midpoint or either control. We needed 20 doubles and six dates with both types. This is a coverage limit. A real pause and a missed click remain possible.

## What was tested

After the complete annotated wearer coda B, we asked whether a nonwearer mark A in a wide gap might indicate masking. [#586](https://github.com/DenisSergeevitch/whales2human/pull/586) and [#654](https://github.com/DenisSergeevitch/whales2human/pull/654) hide known clicks. Here a gap itself supplies no proof there was a click. [#628](https://github.com/DenisSergeevitch/whales2human/pull/628) measures two peaks within a click. No intervention, listener response or biological identity is implied.

We used 12 receivers on separate dates in [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment), with 9,604 A marks. Of 1,078 B rows, 39 were too short or incomplete and 783 had no qualifying flanks. In the other 256 rows we took only the first gap with both neighbors 35–300 ms and a larger-to-smaller ratio ≤1.2. We removed 10 conflicting wearer credits on other tags (equal counts and all gaps within 2 ms). Another 113 lay outside both ratio bands. This left 131 ordinary gaps (0.9–1.1 times the mean flank) and 2 doubles (1.8–2.2). The time of another recorded click can differ from its emission time. Echoes, travel and unmarked calls remain unresolved.

| Tag | Ordinary | Double | Exact S01 match | A hits at 35%, 50%, 65% in ordinary gaps |
| --- | ---: | ---: | ---: | --- |
| 061b | 28 | 2 | 19 | 0, 0, 0 |
| 078a | 10 | 0 | 10 | 0, 0, 0 |
| 085a | 23 | 0 | 23 | 0, 0, 0 |
| 090a | 11 | 0 | 11 | 0, 0, 0 |
| 091a | 12 | 0 | 12 | 0, 1, 0 |
| 097a | 6 | 0 | 6 | 0, 0, 0 |
| 103a | 25 | 0 | 0 | 1, 0, 0 |
| 106a | 12 | 0 | 12 | 0, 0, 0 |
| 119a | 4 | 0 | 4 | 0, 0, 0 |

The other three receivers contributed no eligible gap. S19A data rows 486 and 870 (one-based, header excluded) had second gaps of 311.0083 and 86.3583 ms. Neither showed A within ±2 ms of 35%, 50% or 65%. Ordinary row 2678 had a midpoint hit and row 3215 had a 35% hit, both on unpaired dates. Subtracting the mean of the two controls from midpoint presence gave zero in both groups on 061b. Matching on pace and local A activity, shifting A by 2 s, or keeping gaps ≥5 s apart also gave zero. The 9,999 ±1 s shifts gave a central 95% range of −0.03571 to +0.01786 and one-sided rank 0.8995. One paired date precludes estimating between-date uncertainty. No positive claim passed the planned rule.

## Checks

Neither double matched [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) by exact REC, onset and role. A post hoc check found matching onset, role, count and all intervals under sw061b002 and sw061b003 instead of sw061b00. These are overlapping annotations. The exact subset still lacks a paired date. The S19A release has no second receiver for day 061.

Codex implemented the analysis and a separate integer-nanosecond recount that found the same two doubles and the same two ordinary hits. The first implementation compared raw Date strings, missing one disputed ordinary gap on 090a (132 ordinary, 2 doubles, contrast zero). A day has multiple spellings. We corrected both checks to use the [deployment date code](../../experiments/translator/README.md). This leaves the planned rule and verdict unchanged.

**Next test.** Obtain at least 20 doubles on six paired dates with synchronized recordings and blind independent click assignments.
