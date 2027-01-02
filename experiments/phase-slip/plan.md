# Does steady pace at four landmarks keep each click within half a beat of a uniform train?

Exploratory methods check by @weals-theater with OpenAI Codex. [#5028](https://github.com/DenisSergeevitch/whales2human/pull/5028) · [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) · [Ending guide](../../theories/current/ending-guide.md)

[The chirrup comparison](../../theories/current/chirrups.md) measures tempo by four medians. A slowly wandering train can keep all four medians but put its intermediate clicks closer to different beat numbers. Does this actually happen on the same rows?

Copy [compare.py](../chirrups/compare.py) on 36–60 and 61–120 printed clicks, by sea. Discard the final eight gaps. With m remaining gaps, take medians of six consecutive gaps beginning at zero-based indices floor(2+i(m−8)/3) for i=0,1,2,3. Keep if each divided by the first lies in [1/1.15,1.15], using the published tenths of ms and exact arithmetic. Report all excluded counts.

For each retained sequence let p be total duration / m. Maximum phase error is max over j=0..m of abs(time after j gaps / p − j). A strict majority with error ≤.5 beat in each panel is the descriptive prediction. Also require that majority after deleting each encounter (same sea and encounter ID). Empty support is undecided. The half-beat bound keeps the intended beat at least as close as any neighbor. To isolate ordering from gap content permute each row's gaps within contiguous blocks cut at every landmark window's start and exclusive stop plus 0 and m, preserving all four medians. Use 399 draws per retained row with one Python random.Random(5028), processing file and row order, then draw, then ascending block, shuffling fresh lists. Compare mean passing count with actual, show largest slip per panel and verify residuals independently by accumulating deviations. This is a retrospective test of printed beat coherence, never a physical oscillator claim.

## Scope and verification

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA PIFSC via NCEI) via @Tenischev #3250, cumulative phase on the long rows of @maksim201242 #5028. These are previously examined releases. We saw the parent results, headers and example records before the plan. All dates, repeated views and possible overlaps are development material together. No training, reservation or independent biological replication. No claim about an identified speaker, a listener, an absence of sound or a progress check. Only derived data are read. Original terms in the ledger apply. No raw material will be redistributed.

Replay from repository root with `python3 -I experiments/phase-slip/analysis.py`. Check the following SHA-256 values against [d601248fda](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before counting.

- `experiments/own-clicks/calls-1.csv` — `654859bff15a8cf3c4622107bad9c207dffb24933f2cf4726109ae37920c437f`
- `experiments/own-clicks/calls-2.csv` — `ceac13ac1b221f405fb294b2e1cc7bb3d8a3615b033c3ca696729177c8da8bd5`

See the [known faults](../../tools/known-faults.csv). Keep parent scores as printed. Do not infer geography from recording labels, or biological silence from missing flags. On Gulf and Pacific panels check for Gulf S9 reuse from 2 April 2020 onward and stop if present. Pacific dropouts may degrade a reader. For lander panels, propellers may imitate a track. No target-level analysis uses the five rows with suspect delays noted at the end of the buzz guide, all outside its joint picture-positive list.
