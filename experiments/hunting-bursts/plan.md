# At a fixed candidate budget do hunting detections cluster in fewer pieces than exposure alone predicts?

Exploratory methods check by @weals-theater with OpenAI Codex. [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) · [#5791](https://github.com/DenisSergeevitch/whales2human/pull/5791)

The [catalogue](../../discoveries/coda-catalogue.md) controls finds per hour and [#5791](https://github.com/DenisSergeevitch/whales2human/pull/5791) examines calibration transfer. Equal counts can still mean very different burdens if many detections fall together. The rival here is uniform exposure over disjoint controls, conditional on the selected tail size in each sea.

Separate round and sea, restrict to hunting=1. Within recorder and recording keep a maximum number of nonoverlapping pieces. Greedily take earliest end (from_s + seconds, decimal), breaking ties by piece ID, then accept starts at or after the last accepted end. Treat all retained seconds as exposure. For each of both (primary) and first, take the top floor(10 × retained seconds / 3600) listed finds on retained pieces by descending printed score, breaking ties by piece ID then at_s then input order. Abstain for budgets below two or insufficient listed candidates. No inference about detections omitted from the published top scores.

Measure the count of unordered pairs among selected finds in the same piece. For k scores independently placed by exposure the expectation is k(k−1)/2 times the sum of squared shares of total seconds. Check using explicit pairs and grouped counts. Report occupied pieces, busiest piece, expected occupied count sum[1 − (1−share)^k], and observed versus expected pair counts. Require a positive excess for the method named `both` in all four panels and deleting each recording date in turn (first eight digits, recompute crop selection and budget). Show first as comparison. The rounds overlap and sounds within a recording can share conditions. This tests a workload assumption, not the presence or absence of calls.

## Scope and verification

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA PIFSC via NCEI) via @Tenischev #5722, grouping the top hunting finds by nonoverlapping sound piece. These are previously examined releases. We saw the parent results, headers and example records before the plan. All dates, repeated views and possible overlaps are development material together. No training, reservation or independent biological replication. No claim about an identified speaker, a listener, an absence of sound or a progress check. Only derived data are read. Original terms in the ledger apply. No raw material will be redistributed.

Replay from repository root with `python3 -I experiments/hunting-bursts/analysis.py`. Check the following SHA-256 values against [d601248fda](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before counting.

- `experiments/coda-catalogue/finder-test/pieces.csv` — `a75f130ea2ed69a1aa52f605a4ada568b666a3b614e418c336fe28cb36294b74`
- `experiments/coda-catalogue/finder-test/finds.csv` — `b7f5b7593db78052f08254b02c635fb940536c4b579b88bcc839d377c579e366`

See the [known faults](../../tools/known-faults.csv). Keep parent scores as printed. Do not infer geography from recording labels, or biological silence from missing flags. On Gulf and Pacific panels check for Gulf S9 reuse from 2 April 2020 onward and stop if present. Pacific dropouts may degrade a reader. For lander panels, propellers may imitate a track. No target-level analysis uses the five rows with suspect delays noted at the end of the buzz guide, all outside its joint picture-positive list.
