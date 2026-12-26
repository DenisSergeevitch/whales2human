# At equal daily volume, 17 time-only choices disagree with the catalogue

The [planned comparison](id-bandcopy-pathtime-plan.md) passes on this inventory. With 183 choices each, confirmed prefix retrieval matched 183 unique catalogue partners. Time alone matched 165, disagreed on 17 and chose one unlisted row. Outside March 31, the difference was **75 versus 72** at 75 choices each. All three remaining disagreements were on April 1. Two dates provided no candidate windows.

## Later queries, with refusals retained

| Worksheet date | Queries | Nonempty windows | Calls per rule | Time agrees | Time disagrees | Time unlisted | Confirmed agrees |
|---|---:|---:|---:|---:|---:|---:|---:|
| April 29, 2014 |56|55|45|45|0|0|45|
| March 19, 2015 |261|0|0|0|0|0|0|
| March 31, 2015 |150|135|108|93|14|1|108|
| April 1, 2015 |78|35|30|27|3|0|30|
| May 12, 2016 |37|0|0|0|0|0|0|
| All |582|225|183|165|17|1|183|
| Without March 31 |432|90|75|72|3|0|75|

Of 582 queries, 281 had unique partners, six were ambiguous and 295 unlisted. Of the 281 unique partners, 58 were outside the held search windows or had no window. The two rules answered 150 of the same queries. On those, they selected different candidates 13 times. Each rule alone answered another 33 queries. The 33 answered only by time contributed four more disagreements and the one unlisted choice. No output concerned an ambiguous query.

## Multiple candidates

All 17 time-only disagreements came from the 96 windows containing at least two candidates. In this slice the main quotas retained 84 time choices (66 agreements, 17 disagreements, one unlisted) and 72 confirmations. Recomputing quotas **within those windows** retained 72 choices per rule. Time matched 54 and retained all 17 disagreements and the unlisted choice. Confirmation matched 72. Outside March 31, time matched 25 of 28 and confirmation matched 28. No inference about unlisted calls follows.

## Controls and limits

The [early clock](id-centre-pathearly.md) trains on the first half of each tag's recordings by minimum start and searches eligible later starts only, within ±1 s. Retain the same queries, including clock failures. Set each day's quota to the number passing prefix and ending checks. Rank all available nearest choices by absolute residual. The [code](id-bandcopy-pathtime.py) freezes both rankings before reading the catalogue. No within-window nearest choice tied. Some residuals tied at a daily boundary, but every tied candidate there fit the quota. Thus the exact marginal tie bounds collapse to the reported counts. [All counts](id-bandcopy-pathtime.csv) include both multiple-candidate comparisons. Boundary fields describe the parent quota in the fixed slice.

Unlike [pathanchor](id-bandcopy-pathanchor.md) and [pathpurge](id-bandcopy-pathpurge.md), this comparison controls daily answer volume with early calibration. The quota uses the whole day's observed confirmation count. [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) selected pairs by timing, including the final marks. The comparison cannot establish online accuracy or caller identity. Independent partner labels remain necessary.

Run `python -IB experiments/id-bandcopy-pathtime.py ../inputs` from the repository root. An optional second argument specifies the directory containing the pinned pathearly, pathboth and pathblind scripts when they are outside the script directory. Exploratory [#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) work for @alitsvin by Codex using [pinned inputs](id-bandcopy-pathorder.md), Assayag et al. S19A, Dominica Sperm Whale Project observations and @lemonleks' pairing catalogue.
