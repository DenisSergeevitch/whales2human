# At nominal live alerts, does a steady run-up distinguish advance hits from warnings that are already too late?

Exploratory methods check by @weals-theater with OpenAI Codex. [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) · [#5518](https://github.com/DenisSergeevitch/whales2human/pull/5518) · [Ending guide](../../theories/current/ending-guide.md)

[Late pairs](../../theories/failed/late-warning.md) compare a wide gap to a narrower gap after matching earlier tempo. Instead take only first-reader live alerts and ask if their *preceding* rhythm separates the useful ones. The rival is simple alert position and gap duration.

Keep every [live_count.py](../own-clicks/live_count.py) cut alert with cut_click nonempty, cut_after=0, cut_sure=1, cut_left nonempty and at least five printed cut_gaps_ms values. All kinds count. Use the printed final gap as trigger, and call the four immediately preceding gaps rising only if all three successive changes are strictly positive. No further minimum rise. Use nominal trigger time and the parent's post-read cut_left as given, classifying 1 or 2 as advance success, 0 as final, >2 as premature. Treat unknown outcomes as excluded. No claim about actual issue time or unseen clicks.

Within sea, encounter, exact integer cut_click and floor(final gap in ms / 20), compare every rising row to every other row with non-rising prefix. Average rising minus control advance success across such pairs, counting ties, and decompose the difference by final and premature outcomes. Require a positive advance contrast in both seas and after any one encounter deletion. No comparable pairs gives no verdict. Report row support, discordant counts, raw rates, encounters with reversed signs and the sensitivity giving each supported encounter equal weight. Verify via direct products of outcome counts. This is conditional on the existing warning stream, with shared controls and retrospective targets.

## Scope and verification

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA PIFSC via NCEI) via @Tenischev #3250, matched prefix slopes among nominal live warnings in live-1 to live-3. These are previously examined releases. We saw the parent results, headers and example records before the plan. All dates, repeated views and possible overlaps are development material together. No training, reservation or independent biological replication. No claim about an identified speaker, a listener, an absence of sound or a progress check. Only derived data are read. Original terms in the ledger apply. No raw material will be redistributed.

Replay from repository root with `python3 -I experiments/gap-recovery/analysis.py`. Check the following SHA-256 values against [d601248fda](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before counting.

- `experiments/own-clicks/live-1.csv` — `a559654b55335acf80512ca3ace4cc79962a5852de3d80b960468659daea2e37`
- `experiments/own-clicks/live-2.csv` — `91f85e1351313b2e1130f8111285c97d76c4de61955b257d3fbbf072ed3a972a`
- `experiments/own-clicks/live-3.csv` — `53b7efb11ac4bb2301c0387385a1d88ebf6b602ca02ca585e1d4f30df86ca540`

See the [known faults](../../tools/known-faults.csv). Keep parent scores as printed. Do not infer geography from recording labels, or biological silence from missing flags. On Gulf and Pacific panels check for Gulf S9 reuse from 2 April 2020 onward and stop if present. Pacific dropouts may degrade a reader. For lander panels, propellers may imitate a track. No target-level analysis uses the five rows with suspect delays noted at the end of the buzz guide, all outside its joint picture-positive list.
