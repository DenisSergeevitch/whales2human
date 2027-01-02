# Recheck the marked train on Watkins 84015

[Report](../../theories/failed/watkins-onset-credit.md) · [Plan](plan.md) · [Post-score calculation](thinning.md) · [Input hashes](inputs.sha256)

From the repository root, Python 3.10+ with SQLite window functions, no network or audio required:

```sh
python3 -I experiments/watkins-onset-credit/audit.py | diff -u experiments/watkins-onset-credit/result.txt -
python3 -I experiments/watkins-onset-credit/recount.py | diff -u experiments/watkins-onset-credit/recount.txt -
```

Expect no differences. Run without optimization so assertions stay active. Both scripts check all five inputs. The first builds candidates, verifies the support cutoff on 1,883 starts and two boundary cases, reproduces the 39/60 timing tie, then matches placements one-to-one. The second uses SQLite window functions for gaps and ranks, range joins for support and distinct ID counts after checking that no qualifying time credits two IDs. Arm 0 is simultaneous support. Both give 11 versus 10 at 601 alerts, 24 versus 20 before sampling within the panel, and 3 versus 3 at 601 if the whole train is required. The extra expectation calculation in [recount.txt](recount.txt) was added after scoring. Its pairs are (eligible times per marked ID, number of IDs).

All views belong to the same spent encounter on 20 March 1984. The scripts use only published derived measurements. Neither reconstructs original waveforms or redoes catalogue alignment.

- [S1818M](../../SOURCES.md#s1818m-watkins-master-tapes) · William A. Watkins and colleagues. William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI. Non-commercial use only. [@ponikarovskii](../watkins-masters/README.md) measured times, delays, trust flags and source labels for both pairs. [@vsem-azamat](../../theories/current/w04-recount.md) placed reference starts. No audio or source tables redistributed.
- [S28V](../../SOURCES.md#s28v-caribbean-repertoires) · Vachon, Hersh, Rendell, Gero and Whitehead (2022), CC BY 4.0. [@maxim-k](../watkins-starts/README.md) aligned marked gaps and measured retention. Use the corrected table after [the clock audit](../../theories/current/watkins-clock-check.md).
- [@eugeneasib](../../theories/failed/watkins-paired-starts.md) defined the candidate and timing rules. [@antonakulov](../watkins-paired-shift-audit/results.md) showed why shifted controls should preserve the pair. Here only the evidence for support shifts, keeping the candidate time fixed.

OpenAI Codex wrote the plan, implemented both counts separately and compared them for @ormeilu. This is a calculation check on reused data. No independent analyst or biological replication.
