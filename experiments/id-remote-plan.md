# Does received level still beat timing on remote recordings?

@alitsvin with Codex. Exploratory transfer of [#636](../theories/current/fifth-stream.md)
and [#1468](https://github.com/DenisSergeevitch/whales2human/pull/1468)
to [S62R](../SOURCES.md#s62r-remote-codas). Both supplied four grouped
marks before a new timestamp. A remote recorder removes the mechanical
advantage of a wearer near its tag. Stable path differences or annotation
choices could still help level. #1056 checked coda onsets and #1382
synthetic mixtures. Here predict worksheet membership at target +3 ms.
No fitting, mark detection, animal identity, hearing or behavior claim.

## Freeze the stream

Check all 33 XLS and WAV pairs against paired-opening.sha256. Use every
numeric first-sheet arrival rounded to the nearest 96 kHz sample. Within
file retain the first occurrence of each identical entire row. The
[#1056 audit](../theories/current/remote-shortage.md) flagged CETI23-037
and 224. Our support check found 38 and 40 excess copies respectively,
173 eligible histories after removing copies versus 155 before. These
counts precede waveform coverage. No assignment outcomes examined.
Using entire rows for duplicate removal makes preparation retrospective.

Sort by sample, sheet row and position. Within file require ABAB or ABBA
for the four immediately preceding marks, span ≤600 ms, target gap
≤600 ms and all four gaps >6 ms. Keep the earliest covered decision and
never reuse either history row in a later history. Do not consume a third
row seen only as target. Never consult future marks, row length or the
target row for assignment. A third row and abstentions count as errors.

## Rules and checks

Use #636 on channel one with durations scaled to samples. Require full
±3 ms windows and nonzero peak deviations and shape norms for all five
marks and copies shifted 30 ms earlier. Center on the earliest largest
absolute departure from the mean within ±2 ms. Prefer smaller mean
absolute log peak difference to the new mark (level) or smaller absolute
log ratio of elapsed time to preceding gap on each track (timing).
Shape prefers larger mean maximum absolute zero-padded cross-correlation
over ±0.25 ms of demeaned unit ±1 ms cuts about peak centers. Keep
level and timing agreements. Resolve disagreements with shape or, as
control, earlier shape. Ties within 1e-9 abstain. A level or timing tie
abstains for both joint rules. Report all five rules and always A.

Weight recording groups equally after pooling trials within each group.
Follow [reply-profile](reply-profile-plan.md) by chaining same-year file
numbers ≤5 apart, joining suffix siblings and documented same dates
(109/116, 184/192, 205/221/225 in 2023). These groups are not independent
dates. Audit identical channel-one PCM by full file and exact five-mark
±3 ms cuts. Merge groups linked by identical audio and keep the first
lexical copy of duplicate audio trials. Flag histories in different files
matching all four gaps to within 2 ms and drop both in sensitivity.
Report sibling matches separately.

Require ≥50 scored trials across ≥5 groups. Otherwise inconclusive.
Require level above timing by >5 percentage points equally weighted by
group and a positive gain after deleting each group. Otherwise retire
the proposed advantage. Report pooled scores, per-file support and
errors, per-group scores, targets outside A/B, disagreements and
absolute difference of prefix mean dB ≤6 versus >6. Separately repeat
with original duplicate rows, omitting 037 and 224, and excluding trials
with clipping (absolute ≥.999 within ±3 ms) or a peak below five times
the population SD 20–5 ms before its mark. No change to the primary
criterion. Follow up with blinded row assignments and independent
localization across documented encounters.
