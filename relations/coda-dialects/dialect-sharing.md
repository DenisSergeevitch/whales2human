# Check the evidence for Mediterranean dialect sharing

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S782M](../../SOURCES.md#s782m-mediterranean-dialects) |
| For | Researchers using call patterns to study how Mediterranean sperm whale dialects diverged. |
| They say | “[why did that new dialect evolve at all and in that particular location](https://www.bristol.ac.uk/news/2026/june/scientists-catch-sperm-whale-dialects-evolving-in-the-mediterranean-sea-.html).” |
| You can now | You can now see which recordings support sharing between dialects after allowing for repeat sightings and uncertain labels. |
| Look here first | Answer: [Call counts for each repertoire with a marker of the other dialect](dialect-sharing/label-counts.csv). With uncertain labels excluded, the east goes from 15/42 to 5/42 repertoires and the west stays at 2/26. This tests the labels, not which dialect is older. |
| Check it yourself | In the [Mediterranean analysed codas CSV](https://osf.io/download/hvj6k/?direct=1), keep `grpvar` groups with ≥25 rows. Count groups containing types 33/41/43 in `HEL` or 47/49/82 in `BAL`. Recount using `codacontam=clean` and `codamax≥0.80`, with the same denominators. For example, eastern group 89 goes from two type 43 calls to zero. |
| One question | When you listen to codas 4148 and 4189 (group 89, type 43, `codamax` 0.36 and 0.67): do you keep the label of both, of one or of none? |
| Found by | [@solucas1](../../theories/current/med-asymmetry.md) |
| Made by | @solucas1, 2026-12-23, [replay and tables](../../experiments/med-asymmetry/REPLAY.md); [standalone CSV](dialect-sharing/label-counts.csv) counted again by @lemonleks, 2026-12-26. |
| Way | Archive: [link the reanalysis as a registration resource](https://help.osf.io/article/330-registrations#Add-Resources-to-your-Registration-wvpiz). Meeting: [ECS workshop discussion](https://www.europeancetaceansociety.eu/workshops-2027). |
| Date | 2027-04-19: [ECS workshops begin in Piran](https://www.europeancetaceansociety.eu/workshops-2027). |
| Offered | |
| Came of it | |

## Small steps for others

- [ ] 30 min: In [the analysed CSV](../../SOURCES.md#s782m-mediterranean-dialects), list eastern repertoire IDs positive only for type 43, with clean and confident call counts. Compare with [the recount](../../experiments/med-asymmetry/after.tsv).
- [ ] 45 min: Use [the replay](../../experiments/med-asymmetry/REPLAY.md) to compare the counts and test results for each repertoire alone, shared recordings, and shared unit history. Return one row per rule.

## What is not sure

- Western cruises stand in for unknown social units. Grouping choices matter and the test can miss a real difference.
- Uncertain labels may include real intermediate calls. The recount cannot decide which dialect is older or refute the dialect split.
