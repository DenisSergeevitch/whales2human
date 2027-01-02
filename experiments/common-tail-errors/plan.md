# When three readers all miss a planted endpoint, how much does independent-error arithmetic understate the count?

Exploratory methods check by @weals-theater with OpenAI Codex. [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) · [#4593](https://github.com/DenisSergeevitch/whales2human/pull/4593) · [Ending guide](../../theories/current/ending-guide.md)

[The original replay](../../discoveries/own-clicks.md) compares endpoint accuracy by reader. Even three failures on one row need not mean a common error mechanism if the readers see mixtures of easy and difficult insertions. Compare joint failures keeping coarse difficulty fixed. [Slow continuations](../../theories/failed/slow-caller-walk.md) are a separate stress panel.

Use all rows with found=1 and three nonempty place_end, voice_end and second_end entries. An endpoint error means any value other than right. Report excluded counts. Test made files separately by sea. Preserve order, exact planted click count and intended loudness in 3 dB bins floor(loud/3) within each sea. Independence within each cell predicts n times the product of its three error rates for all three failing. Also report unstratified expectations and the possible overlap under arbitrary dependence, sum max(0,total errors − 2n) to sum min(error counts). A triple failure need not be agreement about which endpoint is correct.

Require observed triple failures strictly above the conditional expectation in both seas and deleting each host recording date, then separately each donor date (eight digits before _HHMMSS in host or donor). Refit all cells. If no variable cell exists, call it undecided. Repeat separately in slow files as a descriptive stress check. Print counts by order and one host-date counterexample where available. Verify the baseline independently by rowwise conditional expectation given place errors and the other two proportions. This compares failure co-occurrence, with no claim that algorithms sharing input or even rows on a given date are independent.

## Scope and verification

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI), [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA PIFSC via NCEI) and [S01](../../SOURCES.md#s01-dominica-dialogues) (Sharma, Gero and colleagues) via @Tenischev #3250, simultaneous endpoint errors in planted calls and slow continuations. These are previously examined releases. We saw the parent results, headers and example records before the plan. All dates, repeated views and possible overlaps are development material together. No training, reservation or independent biological replication. No claim about an identified speaker, a listener, an absence of sound or a progress check. Only derived data are read. Original terms in the ledger apply. No raw material will be redistributed.

Replay from repository root with `python3 -I experiments/common-tail-errors/analysis.py`. Check the following SHA-256 values against [d601248fda](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before counting.

- `experiments/own-clicks/made-gulf.csv` — `31b591a46ee07880b7e423528eb33d1f1c2edfa4c41d7b18326b92ca9c0b8d12`
- `experiments/own-clicks/made-pacific.csv` — `0e0b6cbc7d48aa08e610acd1c2914ed71cd3af5c6b79df365b1729a6dc25973a`
- `experiments/own-clicks/slow-gulf.csv` — `3f3f5ec5a5ea9c90ca7c199c802d1ab3d6cd18130dde4eefb9a8f5b1ccf46c92`
- `experiments/own-clicks/slow-pacific.csv` — `28d35d56924623cbf044897dd7538227408ae3e6423f063ce632af34853d247b`

The [fault ledger](../../tools/known-faults.csv) flags Gulf S9 copies from 2 April 2020 onward, Pacific dropouts and suspect locations. Use only the parent table's recorded scores and labels. Stop if a dated Gulf S9 key reaches that interval. Make no location, direction or continuous coverage claim. Planted patterns where used are fixed test inputs, including any inherited timing defects.
