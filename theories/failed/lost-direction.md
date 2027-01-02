# Without voice keys the Hawaii direction contrast can reverse in two date omissions

T-5985 · [#5985](https://github.com/DenisSergeevitch/whales2human/pull/5985) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/e8894ad6bda31d968d20ceb56cc5d5114ba3cfdb/experiments/lost-direction/plan.md) · [Analysis](../../experiments/lost-direction/analysis.py) · [Output](../../experiments/lost-direction/result.txt) · Related [#5778](https://github.com/DenisSergeevitch/whales2human/pull/5778), [#3086](https://github.com/DenisSergeevitch/whales2human/pull/3086), [#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539)

**The resolved long-minus-short difference is 40.93 points. Completing every unresolved transition leaves 3.53 to 53.86 points overall but can reverse the sign without 19 July or the September group.**

The [voice comparison](../current/voice-weights.md) uses only adjacent calls with two usable voice records and a clear delay difference. This audit restores the excluded transitions as unknown outcomes, leaving adjacency fixed.

| Pause after the first call | Close | Far | Ambiguous | Missing voice | All |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.6 to under 2.5 s | 25 | 37 | 2 | 10 | 74 |
| 2.5 to under 10 s | 182 | 42 | 22 | 94 | 340 |

Give every unresolved short pair the close label and every unresolved long pair the far label. Even then 182/340 is greater than 37/74. Allowing only absent voices to vary, dropping ambiguous rows, gives a minimum of 8.62 points. Letting only ambiguous rows vary gives 31.80.

Without 19 July 2017 the full lower limit is −7.45 points. With all short unknowns close, at least 15 of 52 unresolved long cases must be close to keep the lead. Omitting the group beginning 18 September gives −2.53 points and requires eight of 108. These exceptions defeat the proposed robustness. Group names in the output use the earliest linked date. No missing record was counted as a silent whale.

**Additional check after scoring.** Missing means that a voice vector is unavailable. The catalogue itself contains delays for all 104 such transitions. Reading those values without the voice check gives five close, two far and three intermediate for short pauses, and 63, 19 and 12 for long. The main analysis deliberately leaves them unconstrained because the original quality and coverage screen still applies.

Using those extra catalogue directions instead leaves 30 close and 39 far in the short arm, 245 close and 61 far in the long arm. Resolving only the remaining 5 and 34 ambiguous cases adversarially gives a lower limit of **+24.76 points**, still +11.17 or more in each omission. This additional calculation isolates the role of accepting direction labels without voice availability. It does not validate those extra labels. The planned voice-screen guarantee still fails.

## What the comparison establishes

Exhaustive counts of possible binary completions agree with both endpoints. The same direction can belong to different callers. Shared calls may restrict feasible assignments. The full-sample lower bound holds even in the larger unconstrained set.

**Next test.** Independently locate the missing and ambiguous calls on new dates before fitting a pause-to-direction rule.

## Replay

Use Python 3.11 or later from the repository root. The script checks the [input version and rules](../../experiments/lost-direction/plan.md) before reading the published summaries. All views are reused. No new recording or manual annotation is required.

```sh
python3 -I experiments/lost-direction/analysis.py | diff -u experiments/lost-direction/result.txt -
```

Expect no differences. See the [complete results](../../experiments/lost-direction/result.txt) for the comparisons and checks.

[S08](../../SOURCES.md#s08-hawaiian-array) (HICEAS 2017, NOAA PIFSC) via @yesetsissenov #1539 and @Tenischev #3086, coverage bounds from catalogue and available voice keys. Only the S08 tables are used. 
