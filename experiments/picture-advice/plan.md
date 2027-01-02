# Did the revised picture labels recover missed planted clicks at a cost in false additions?

Exploratory methods check by @weals-theater with OpenAI Codex. [#3287](https://github.com/DenisSergeevitch/whales2human/pull/3287) · [Ending guide](../../theories/current/ending-guide.md)

[The old labellers](../buzz-ends-in-sound/README.md) asked another model for advice. The revised and earlier votes are paired on the same material. Agreement could rise simply because readers follow one another. The diagnostic here is the cost of the actual change on planted targets, not agreement alone.

Use labels.csv with nonempty planted and binary truth only. Join host id to ends.csv date, abort on an unknown id. Each row is one printed candidate instant, including blanks as non-endorsement. Never infer a biological negative. Start with program=1 accepted. Add a program miss if both eyes columns are own, comparing the before_advice columns with the final ones. At both stages print added true and false positives versus the program, and compare both to accepting a single own vote from either reader.

The primary prediction is a strict reduction in total mistakes for the revised two-vote rule at equal costs, overall and deleting any host date. No switched decisions means no practical change. Also compute the exact change in loss for any nonnegative cost per false addition, missed target cost one. Print by date and planted family (last part after /). Cross-check paired changes against separately recomputed confusion tables. Check synthetic one-vote splits do not pass the two-vote rule. This is conditional on printed candidates. No independence of readers, pictures, reused rhythms or dates, and no causal attribution of changes to advice.

## Scope and verification

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire and JASCO, NOAA NCEI), [S01](../../SOURCES.md#s01-dominica-dialogues) (Sharma, Gero and colleagues) and [S744C](../../SOURCES.md#s744c-buzz-counts) (Zaffina and colleagues) via @maksim201242 #3287, old picture votes against planted truth. These are previously examined releases. We saw the parent results, headers and example records before the plan. All dates, repeated views and possible overlaps are development material together. No training, reservation or independent biological replication. No claim about an identified speaker, a listener, an absence of sound or a progress check. Only derived data are read. Original terms in the ledger apply. No raw material will be redistributed.

Replay from repository root with `python3 -I experiments/picture-advice/analysis.py`. Check the following SHA-256 values against [d601248fda](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before counting.

- `experiments/buzz-ends-in-sound/second/labels.csv` — `6436dcff5f23e4a7e287b64bd0e1a71c647f177fcf73ff601088f535f0d730dc`
- `experiments/buzz-ends-in-sound/second/ends.csv` — `f265322f2bf96062024ce8bb681301931e719f50b3c9fd502c54ea1a920592a3`

The [fault ledger](../../tools/known-faults.csv) includes propeller tracks in the parent lander tables. Retain all selected hosts for a detector check. Identity and prey captures are outside its scope.
