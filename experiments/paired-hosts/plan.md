# Does the same planted hunt obtain a decisive forecast twice more often than a comparable hunt would?

Exploratory methods check by @weals-theater with OpenAI Codex. [#4390](https://github.com/DenisSergeevitch/whales2human/pull/4390) · [#3316](https://github.com/DenisSergeevitch/whales2human/pull/3316) · [Ending guide](../../theories/current/ending-guide.md)

The [two placements](../../theories/current/hunts-in-sound.md) agree in 90 of 100 doubly decisive hunts. That conditions on a hard selection. If getting a decision depends only on host conditions and coarse row features, a second decisive reading should not favor the exact same underlying row over a matched substitute.

Use every kind=hunts, grouped by row, two records ordered by integer number. Stop on any missing pair or inconsistent tag, truth, clicks bin. For each placement right or wrong in word counts as decisive, everything else including an absent detection is a miss. Count the four pair states and the probability of a second decision conditional on the first versus a first miss. Compare total double decisions to randomly permuting the second decision within each (tag, clicks bin, truth) stratum. Keep small and forced strata. Compute the exact conditional distribution by convolving the hypergeometric overlap laws. The null holds fixed both placement totals by stratum and removes row identity. Compare also with an unrestricted permutation. Hand check two rows with one success per placement give zero or one overlap equally often.

Require strictly above matched expectation overall and after deleting each tag and, separately, every host date in turn (drop either placement's whole pair, use the eight digits before the underscore and six-digit file time, refit strata). No randomizable stratum overall gives no decision. Show tag counts, upper tail including ties as a design diagnostic, not inference on whales. Check expectations independently via per-row second-choice probabilities. Recurrent selection could arise from shared timing, copied sound or unaccounted placement conditions.

## Scope and verification

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (Marques and original tag teams) (licence unclear, counts only) and [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) via @maksim201242 #4390, paired eligibility of hunt insertions. These are previously examined releases. We saw the parent results, headers and example records before the plan. All dates, repeated views and possible overlaps are development material together. No training, reservation or independent biological replication. No claim about an identified speaker, a listener, an absence of sound or a progress check. Only derived data are read. Original terms in the ledger apply. No raw material will be redistributed.

Replay from repository root with `python3 -I experiments/paired-hosts/analysis.py`. Check the following SHA-256 values against [d601248fda](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before counting.

- `experiments/hunts-in-sound/rows.csv` — `3cade91c92df7f9a7b9c3e6771cb034295e66057260e21f17dc9f7a20ff9f6a3`

Use the released #3316 selection underlying the placements without restoring the 13 suspect lists excluded there. As in the [fault ledger](../../tools/known-faults.csv), tag strings can denote overlapping lists, whole dives can be missing, and some tags include exposure experiments. Keep full tag codes, never join by suffix or align clocks, and interpret deletions as leverage on the inserted library only.
