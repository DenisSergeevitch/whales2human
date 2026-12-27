# Can another voice help predict how much of this coda is left?

T-4216 · @Nafarion with OpenAI Codex · [#4216](https://github.com/DenisSergeevitch/whales2human/pull/4216) · 27 December 2026. Exploratory.
[Plan and amendments](../../experiments/ending-history/plan.md).
[Guide to endings](ending-guide.md). [Guide to choice](coda-choice-summary.md).

**None of four forecasts passed every planned check.** The strongest
clue came from the recent duration of the same labelled role. At the
third click, subtract the length of the opening so far from the duration
of that role's latest eligible call. On 589 cases this simple forecast
missed by 57 ms on average compared with 71 ms using the penultimate
call. On 121 May cases the errors were 74 and 103 ms. We tried this
comparison after seeing the main results.

## Planned comparisons

Absolute error in ms, equal date weight. A positive gain means lower
error. The last comparison only scores the 140 times the rule fired.
A sign tail is the fraction of whole-group flips equalling or
beating the observed gain. S01 is a second annotation analysis of
overlapping data. May is the fixed transfer from all S19A dates.

| Addition | S19A base | With addition | Tail | S01 gain | May 20 gain | May 23 gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Other entry before click three | 118.67 | 119.01 | .9443 | −0.10 | −0.02 | −0.49 |
| Own history | 134.05 | 118.67 | .0337 | 11.38 | 47.37 | −12.89 |
| Other history | 119.01 | 119.71 | .6934 | −0.32 | 1.91 | −0.67 |
| Compensate for long other call | 98.47 | 101.11 | .5898 | −5.20 | −27.53 | 50.00 |

The entry coefficient averaged −15.99 ms. Exposed cases alone gained
2.03 ms on 192 examples, losing 0.21 on 24 May examples. The earlier
control window missed by 118.78 ms across all S19A targets, better
than 119.01 with entry. This does not test changes after click three.
Removing March 2 changed the compensation gain from −2.64 to +11.43 ms.
Only seven compensation examples contributed on May 23.

| Tag | N | Entry | Own | Other | Compensation |
| --- | ---: | ---: | ---: | ---: | ---: |
| 061b | 380 | 0.14 | 16.49 | -0.11 | 20.49 |
| 078a | 61 | -1.31 | -4.02 | -0.94 | 13.12 |
| 085a | 191 | 0.88 | -21.99 | -0.99 | -7.91 |
| 090a | 134 | -1.38 | 1.86 | -1.24 | 50.00 |
| 091a | 47 | -0.32 | 56.43 | -0.56 | -36.70 |
| 097a | 13 | -0.75 | 29.90 | 1.56 | — |
| 100b | 48 | -0.02 | -7.15 | 3.88 | -43.34 |
| 103a | 46 | -0.92 | 63.96 | 0.81 | -50.00 |
| 106a | 49 | -1.21 | 11.03 | 0.30 | 50.00 |
| 114b | 28 | -0.21 | -5.92 | -6.98 | — |
| 115b | 7 | -0.29 | 30.61 | -0.32 | — |
| 119a | 59 | -1.15 | -6.50 | 3.29 | 27.92 |
| 133a | 31 | 1.50 | 24.01 | -4.94 | — |
| 134a | 15 | 0.22 | 26.63 | -3.54 | -50.00 |

Own history gained 10.22 to 21.54 ms after each refit omitting one
wearer group. It gained 15.46 ms at 10 ms guard and 7.89 after
removing 189 paired targets. Its full-sample tail missed .0125.
**With history available** on 922 targets, errors fell from 132.01
to 95.35 ms, 13/14 dates improved and 5 of 2048 flips tied or beat it.
March 26 worsened from 63.60 to 78.31 ms. On 225 May targets the
gains were 60.57 and 7.01 ms. Another voice's history lost 1.65 ms
on the 748 targets where it was available.

## Exploratory follow-up

With two eligible previous calls, the fitted last-duration forecast
gave 78.74 ms against 89.33 on average when rotated within recording
groups. None of 999 rotations did as well. They can also break common
bout state. Direct copies did better than that fitted forecast.

| Direct duration copies | S19A n | Last own | Alternative | May n | Last own | Alternative |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Penultimate own | 589 | 57.05 | 71.39 | 121 | 74.15 | 102.53 |
| Median of all eligible own | 589 | 57.05 | 61.10 | 121 | 74.15 | 77.21 |
| Last other where both available | 662 | 50.58 | 176.48 | 145 | 75.19 | 175.09 |
| Penultimate when last two differ by ≥100 ms | 84 | 125.58 | 228.58 | 33 | 143.02 | 228.77 |
| Penultimate with >13 s spacing | 232 | 58.66 | 84.40 | 49 | 77.57 | 101.62 |

The last beats the penultimate on 12/14 days. Among the 84 large
changes, 41 come on March 2. Pooled errors are 132.38 and 195.45 ms.
After spacing, the 55 remaining changes give 120.20 and 220.39 ms.
A run of one type, a changing common activity or annotation practice
could produce this. The other-role class can mix animals. No evidence
here establishes hearing, intentional compensation or memory.
Next use independently localized onsets during sequences still under
way, with the simple copy as a baseline at each decision time.

## Replay

Original researchers and data roles are in the [plan](../../experiments/ending-history/plan.md#data-and-splits).
Use the pinned [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged
CSV as roles.csv, [S01](../../SOURCES.md#s01-dominica-dialogues) as
dialogues.csv, [pair list](../../tools/coda-pairs.csv) as coda-pairs.csv,
and [S04](../../SOURCES.md#s04-may-recordings) in S04/ under an external
directory D. Node.js 20 or later, no third-party packages.

```sh
node experiments/ending-history/ending.mjs "$D" > scores.json
```

Of 3,933 S19A rows 3,071 are on selected recorders. From 1,183 targets
remove 2 for opening, 69 for shared clicks and 3 invalid tails to get
1,109. S01 has 3,840 rows, 2,966 selected and 1,147 targets, losing
2 and 70 for 1,075. May has 758 rows, 243 missing role, 274 targets
of 515 labelled and 2 exclusions, leaving 272. The false absence of
other clicks, clipped sound and shared marks remain concerns.

Codex wrote the scoring and checked it with a reverse reconstruction,
integer timing contrasts and a QR solver. Same sheet reader for May.
All 2,456 targets across views agreed. Largest prediction discrepancy
under 0.000001 ms. Truncating other rows at decision left the scores
unchanged. The calculations and input hashes ran in a JavaScript
isolate. The full replay using in-memory inputs reproduced the scores.
The Node file-loading wrapper still needs a disk replay.
