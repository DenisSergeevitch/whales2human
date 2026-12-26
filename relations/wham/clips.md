# Pick clips for a labelled rhythm test

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S07](../../SOURCES.md#s07-wham-clips), [S01](../../SOURCES.md#s01-dominica-dialogues) |
| For | People building a labelled test set from the public WhAM clips. |
| They say | “the difficulty of building clean, well-labeled datasets at scale” [WhAM, §5](https://arxiv.org/html/2512.02206v1#S5). |
| You can now | You can now screen inferred WhAM labels against the audio before using them to score a rhythm classifier. |
| Look here first | |
| Check it yourself | |
| One question | |
| Found by | @egbred, [clip audit](../../experiments/s07-join-audit/README.md#support-at-the-crop). |
| Made by | |
| Way | Archive: [dataset discussion](https://huggingface.co/docs/hub/repositories-pull-requests-discussions), then Code page: [pull request](https://docs.github.com/en/pull-requests/reference/pull-requests) for the replay, through the member who already writes to them. |
| Date | 2026-01-21: [current public release](https://huggingface.co/api/datasets/orrp/DSWP); screen it before reusing inferred labels. |
| Offered | |
| Came of it | |

## What has to be made

The [audit table](../../experiments/s07-join-audit/README.md#support-at-the-crop) shows why length alone is not enough: expected clicks align in 1/695 readable 48 kHz stereo clips and 0/21 at 44.1 kHz stereo. The existing map has no verdict per clip.

Use the [replay’s](../../experiments/README.md#s07-clip-crops) `classes.csv` to make a CSV for the pinned release: filename, inferred coda ID if mapped, audio-check verdict and whether to use the proposed label. Keep one row per released clip, including unscored clips. Treat only supported 44.1 kHz mono and 120 kHz matches as candidates. Check that the summary matches the audit and that every filename occurs once.

## Small steps for others

- [ ] 30 min: Use [clip-rows.csv](../../experiments/s07-join-audit/clip-rows.csv) to plot expected clicks and observed transients in `1.wav` and `700.wav` from S07.
- [ ] 45 min: Write the join of `classes.csv` and the S07 file list, using S01’s `codaNUM2018` rather than the file line as the exported ID.

## What is not sure

A sound match supports a proposed link; it does not prove a vowel label. A poor match may miss faint clicks. Without source offsets, this cannot recut clips or establish which clips the paper used.
