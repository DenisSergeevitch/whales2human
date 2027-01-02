# When the two forecasts disagree, which way does B's return go?

26 December 2026 · @raphaelorlev with OpenAI Codex · T02 · Exploratory comparison on previously studied recordings.

The [post hoc check in #3491](https://github.com/raphaelorlev/whales2human/blob/522cf8f2f5fc8a08dea16069675a56ebf2f27afd/experiments/target-clock-bouts/README.md) gave almost the same error for B's own progress and A's tempo on 103 cases. Reuse those dates **only to train the history forecast**. If A's tempo adds information beyond progress, it should beat progress when the forecasts disagree on six later S01 dates and the two May dates of [#270](../../theories/failed/target-clock.md).

Both cues and the May tempo losses are public. We have seen #270's May examples and counts. We checked prior work, open PRs, [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062), hashes and recording, role and schema metadata. We have not scored disagreements on the eight dates. No tuning, new holdout or claim about an absent response. This asks about the timing of a recorded return given that it occurs. It does not reopen the [two-second pause or joint-start tests](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question).

## Inputs and clocks

Verify the files in the [manifest](../lead-runs/inputs.tsv). Use one view of each date. Keep all annotations and simultaneous tags of that date together. Never train on test rows.

| Use | Dates and tags in order |
| --- | --- |
| Fit, [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) | 16, 24, 29 Apr 2014 and 2, 19, 26, 31 Mar 2015. 106a, 114b, 119b, 061b, 078a, 085a, 090b, as in [#270](../target-clock-plan.md). |
| Score, S01 | 1, 7 and 10 Apr 2015, 24 Apr, 12 and 13 May 2016. 091b, 097a, 100b, 115b, 133a and 134a from the [later tag list](../../theories/failed/phase-forecast.md#coverage-and-limits) restricted to S01. These dates were [already used](../../theories/failed/dive-state.md). |
| Score, [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings) | 20 and 23 May 2018, sw140b and sw143a, exactly #270's 23 launch sheets. No second view of 20 May. This date also appears in [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), used for depth elsewhere. |

S01 uses decimal TsTo seconds plus consecutive ICI1 through nClicks−1. Screen all tags on each date before selecting one. Dispute both label-1 rows on different tags with the same nonempty gap count and all corresponding gaps within 2 ms inclusive. Follow [T-2623](../number-scope/make.py) within sw061b002, 003, 004 and sw100b003. Assign each row the [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) Bout minimizing (absolute start difference in decimal seconds, numeric Bout) on its tag. Count matches beyond 2 ms. This is the same sound. Never join different REC values. Other recordings stand alone.

For S04 read the first worksheet, rows after the header. Ignore sw140b_Coda_27 and sw143a_Coda_8 for source ambiguity and drop entire sheets without complete binary Focal in column two. Use consecutive nonblank click seconds from column five, decimal from the string form of each float. Reject data errors such as internal blanks or non-increasing marks. One group per retained sheet. No cross-tag veto here.

## Locked comparison

1. Within each group sort by onset then row. B is S01 role 1 or S04 Focal 1. For each B, require its immediate successor to be another label A starting in (0,8] seconds from B. Fix the first following B starting in (0,8] seconds from A. Do not skip any disputed start or substitute another return. A must reach click five by A+1 s. Reject tied onsets of any of the three rows and disputed B anchors or returns. A missing return is unknown. Use the [original reader and exclusion order](../target_clock.py) at 4716f7aa.
2. At A+1, score only those returns strictly ahead. Early means by A+3 s inclusive. The two history bits at A onset are age of B <2 s and count of all onsets in [A−8,A) <3. In each cell set p=(early+1)/(scored+2) on the 103 training cases. Stop and reconcile if training counts or #270's May counts (23 and 7) differ.
3. **Tempo** raises p by .10 if A5 is strictly before A+0.500 s, lowers it by .10 otherwise. **Progress** does the same if the preceding B's fifth mark arrived strictly before A started, lowering p otherwise, including ties and fewer than five marks. Clip to [0,1]. Both rules use A's onset. Only tempo needs the following clicks of A. This is a catalogue comparison conditional on later eligibility.
4. **Primary** on opposite adjustments only, average squared probability error of progress minus that of tempo within each date, then equally across dates with disagreements. Positive favors tempo. Report both errors and p's error, wins, misses, exclusions and all dates, also the all-case and pooled scores. Show an example and allow a row-level replay.
5. Compare the mean with every way of swapping the two methods on whole contributing dates (including identity and ties). Report the upper fraction at least as large, its minimum possible value and all single-date deletions without retraining. This reference assumes exchangeable method labels by date. Shared callers and adjacent dates weaken that assumption. Five dates with nonzero differences are necessary even to reach .05. This is a resolution check, not power to exclude a biological effect.
6. A tempo advantage must have positive primary gain against both progress and history, a positive gain over progress in each archive and after every date deletion, and upper fraction ≤.05. A nonpositive primary difference fails the directional prediction in this sample. Missing disagreement coverage or other missed gates leave a positive result unresolved. No change to the earlier transfer verdict.

## Try to break it

Keep training fixed. Report the primary comparison again (a) excluding triples with any marked click within 2 ms inclusive of another row's mark in the group, as in #270, (b) excluding trials with fewer than five B anchor marks or an absolute gap of ≤4 ms between B5 and A onset (±2 ms per mark), and (c) using unsplit S01 REC for test cases. Separately omit 1 April next to the last training date. These checks cannot promote a loss. A resumed caller can share a row with a later trial.

For an ordered control, rotate the binary A flags among **all** scored cases within each recording, conversation and history cell in A onset order. Keep B fixed. Use every offset, including zero and repeats. Give each scored date equal weight on **all** cases so a change in which flags disagree cannot remove a date. Count exactly the fraction reaching the observed mean advantage over B and how many cases lie in groups whose score can vary. A small tail cannot establish exposure. Compare this with the [chance guide](../../theories/current/chance-summary.md).

No timing adjustment across receivers, source localization or inference of animal identity. [TBB appears on more than one date](../../SOURCES.md#which-recordings-overlap), including 119b in training and 097a in the later sample. The labels cannot exclude masking, echo, shared activity or responses underway. A behavioral test needs independently localized sources, clock and arrival bounds, continuous coverage and prior movement.

Run `python3 -I experiments/return-disagreements/score.py "$D"` with xlrd 2.0.2 and original files under the manifest paths outside the checkout. Independently reconstruct the disagreements, directional losses and whole-date comparison. No data redistribution.
