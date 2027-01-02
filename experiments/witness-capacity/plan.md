# Can all three-date Gulf rhythm matches be supported without reusing a clear coda?

T-5738 · [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738) · [Related work](../../theories/current/shared-rhythm.md) · @weals-theater with OpenAI Codex · 2027-01-02

## Design

[Three mutually similar matches](https://github.com/DenisSergeevitch/whales2human/pull/5934) asked which witnesses can agree within a target. I ask whether evidence can be allocated across all targets at once. These are exactly the same 565 flagged rows. Overlap between their neighbourhoods could give many nominally strong matches from a small shared pool. A witness is a catalogue row, not an independent whale.

Take [surer-gulf.csv](../coda-new-places/surer-gulf.csv) IDs as fixed targets, looking up gaps by ID in the main and left-out Gulf tables. Use all clear rows as candidate witnesses. Check all have UTC and no S9 from 2 April 2020 on. Rebuild the [published rule](../coda-new-places/surer.py): same nClicks, other UTC day, root mean squared natural log gap ratio over nClicks−1 gaps strictly below .06. Check other_dates against the printed count.

Require three slots per target, at most one from any day per target. Compare free reuse with giving each clear row capacity one across the entire panel. Maximize **slots** filled, partial triples allowed. Use a directed network from source to target (capacity 3), then target-specific day (1), then each matching clear row from that day (1), then sink (1). The prediction of fully separate support fails at even one empty slot in the optimum. Repeat after removing each consecutive-date block of all targets and clear witnesses on both sides. Drop newly unsupported targets (<3 remaining witness dates) before solving each omission. This isolates reuse from direct loss of a date. The minimum number of incomplete triples is bounded below by the ceiling of unfilled slots divided by three. No inference about truth of a call follows from this stress test.

Exploratory audit of published [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) summaries (BOEM, Cornell and WHOI, NCEI terms), Gulf 2018–20, all reused by T-5722 and T-5738. I read prior results, headers and example rows. No new split, training or audio. No prediction at a listener, timing shift or independent caller assignments. Finder grades carry the original echo and continuation assumptions. No progress check. SHA-256 below. Requires SciPy with sparse maximum flow.

- `experiments/coda-catalogue/codas-gulf.csv` · `d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d`
- `experiments/coda-catalogue/left-out-gulf.csv` · `525a15b47cc93d01d28c8526abef15eb4c3c30ffb822ba3867dcfde79a816d41`
- `experiments/coda-new-places/surer-gulf.csv` · `76a1a6a14465be70a26b60fa93908442e9b3f26666273d95dc28928dfb3101ba`

## Provenance and scope

Reuses @Tenischev’s T-5738 `surer-gulf.csv` and T-5722 Gulf catalogued and excluded rows from BOEM, Cornell and WHOI to bound clear-call reuse. See [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) for original credit and terms. The source revision is [`83d5a51041`](https://github.com/DenisSergeevitch/whales2human/commit/83d5a51041ea7833dcaa172b656c794e1a9f8be0). This is an exploratory audit of derived results. All overlapping views stay in development. No new encounters are reserved and no absence of listener response will be inferred.

Run from the repository root with `python3 -I experiments/witness-capacity/run.py`.
