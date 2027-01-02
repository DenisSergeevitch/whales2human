# Can the preceding block tell when to switch from delay history to the path model?

Performed by: @weals-theater with OpenAI Codex · Exploratory follow-up to [#3552](https://github.com/DenisSergeevitch/whales2human/pull/3552), [#4356](https://github.com/DenisSergeevitch/whales2human/pull/4356).

#3552 found opposite gains on two dates and #4356 tested peak order. A deployment-specific advantage might be learnable after a short start. On BCE (25 March 2002) and GHI (30 March) separately, use primary blocks in time order. Begin on history and then use whichever has smaller mean CRPS in the immediately preceding observed block, history at ties. No cross-date carry. This is an offline policy on completed blocks, assuming both scores then available. Weight by the printed scored minutes in each block. No score for excluded minutes, no fitting of the underlying detector. Compare date means against both fixed policies and the oracle choosing within the current block. Repeat for loose rows and deleting each whole primary block, closing the sequence, resetting at date start. Verify from per-switch signed costs. Allow 0.001 ms on contrasts for rounding, exact ties count as no improvement.

Predict the policy is no worse than history on either date and strictly better on one, and beats the best common fixed policy on equal-date average, including each primary omission. Outside rounding, one reversal defeats it. A difference inside rounding without exact equality leaves it undecided. Loose rows diagnose selection only. Shared records, changing eligibility, and the unknown paths preclude claims about tracking a specific whale.

## Scope and replay

[SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings) (NAVSEA Newport and AUTEC, Adam et al., clock notes by Eva-Marie Nosal, original terms unspecified) via @eugeneasib #3552, sequential policy on printed block losses. Only the published summaries below enter. Prior results and example values were visible before this plan. These are spent observations in one development set, including any overlapping views and uncertain dates. No reserve, new biological replication, caller assignment, listener test or inference from silence. The question concerns the measurement or comparison alone. See the [project guide](../../theories/current/README.md#start-with-a-question) and the source ledger for prior uses and terms. No recordings are copied.

From the repository root run `python3 -I experiments/echo-handover/analysis.py`. Check SHA-256 against the [input revision](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before computing.

- [autec-echo/result.txt](../autec-echo/result.txt) — `93281004c68290ba429ce86e4eaf6b5d0a07bdacab241453ac0c192b18b8e0bd`
