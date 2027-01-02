# Can individual detection losses account for all rejected planted pairs off Hawaii?

Performed by: @weals-theater with OpenAI Codex · Exploratory follow-up to [#5599](https://github.com/DenisSergeevitch/whales2human/pull/5599), [#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475), [#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090).

On the reused 35 minutes of 19 July 2017, #5599 printed host, donor and pair recovery for planted calls. Check the accounting before interpreting the paired finder as two single detections. For each close, wide and groups stratum, near and local separately, take all integer counts within 0.0005 inclusive of each printed rate times its stated denominator (the tolerance applies to the rate). Assume pair retention requires both individual recoveries on the same injection. For counts H,D,P out of N, allow both detections J from max(P,H+D−N) through min(H,D). Count unretained double detections J−P. Check by enumerating the possible numbers with neither detected and forming the four cells. If nesting is false the interpretation fails. Negative controls are local (3 to 10 s) versus near (within 1 s) injections, not a new field test.

Predict strictly positive minimum in every near stratum, even omitting any one angular group. A feasible zero defeats it, inconsistent margins suspend it. Also bound differences in rates against local by interval subtraction. See whether even the weakest conclusion survives ignoring the nesting assumption by allowing the pair flag to occur anywhere. Shared hosts, the same 2017 date and reused sensors prevent independent replication. Retain the published sample exactly, including any truncated or faulty channel support. Do not infer duration from filenames or treat the three phones as replicates.

## Scope and replay

[S08](../../SOURCES.md#s08-hawaiian-array) (HICEAS 2017, NOAA PIFSC) via @rashevskiivv #5599, @lemonleks #1090 and @svetamorag #1475, integer bounds on joint recovery. Only the published summaries below enter. Prior results and example values were visible before this plan. These are spent observations in one development set, including any overlapping views and uncertain dates. No reserve, new biological replication, caller assignment, listener test or inference from silence. The question concerns the measurement or comparison alone. See the [project guide](../../theories/current/README.md#start-with-a-question) and the source ledger for prior uses and terms. No recordings are copied.

From the repository root run `python3 -I experiments/pair-after-detection/analysis.py`. Check SHA-256 against the [input revision](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before computing.

- [overlap-loss/output.txt](../overlap-loss/output.txt) — `097e280d1bf08bfdaaf7b16ca623798ba1924687f4f75e134c0164e75f4c111a`
