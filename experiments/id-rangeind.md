# A second range calculation finds three declarations after reference removal

[Plan](id-rangeind-plan.md) · [Code](id_rangeind.py) · [Counts and omissions](id-rangeind.csv)

Of 19 single-microphone sequences, 18 passed signal quality. Across these, 76 candidate comparisons had at least two supported minutes. The ten reference sequences contributed 37 comparisons and each had an eligible competitor. Only six microphone/track pairs supplied references, below the planned eight.

| Method | Correct | Wrong | Held | Declared after removing reference | Declared on unverified sequences |
|---|---:|---:|---:|---:|---:|
| Two echoes at 20% | 5 | 0 | 5 | 3 | 3 |
| Surface only at 20% | 1 | 1 | 8 | 2 | 4 |
| Nearest two-echo error | 8 | 2 | 0 | 10 | 8 |
| Nearest surface error | 6 | 4 | 0 | 10 | 8 |
| Most supported minutes | 3 | 5 | 2 | 9 | 5 |

All five two-echo holds had multiple passing tracks. Removing the reference left a unique candidate in three cases. This violates the zero-substitution rule. Single-microphone omissions left one to three substitutions, and dropping sequences for one reference track while retaining the candidate pool left two to three. Removing the [suspected doubles](measured-whales/details.md#two-doubles-among-the-judges-whales) 2 and 4 as candidates and excluding their reference sequences left six correct in nine and two substitutions. These are diagnostics on shared detections. They do not establish true absence or individual identity.

## Verification

Run `python3 -IB experiments/id_rangeind.py` with Python 3.11. The script pins the published [#3251 tables and constants](https://github.com/DenisSergeevitch/whales2human/tree/30d891b501f254b3f809d978877b1b68731136dd/experiments/measured-whales) by @Tenischev, derived from [SMONACO](../SOURCES.md#smonaco-bahamas-workshop-recordings), NAVSEA Newport and AUTEC, 25 March 2002. It extracts only literal receiver geometry from the syntax tree of count.py and implements interpolation and both formulas with the standard library. All 20 rounded reference errors matched the published two-echo and surface fields.

The complete passing sets matched the primary replay. SHA-256 `a64a0cb448561af3164fabfa7f13118ff728a2f98679a2cb02da281c4ebfdf84` covers the 19 sequences in file order. Each line contains microphone, sequence, concatenated sorted two-echo passing IDs and concatenated sorted surface passing IDs separated by commas, with empty lists left blank and LF after every line.
