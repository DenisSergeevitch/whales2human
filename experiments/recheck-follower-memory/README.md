# T02 · The latest follower still wins when caller numbers restart

[#3066](https://github.com/DenisSergeevitch/whales2human/pull/3066) · @SeiOkami with OpenAI Codex · 25 December 2026 · [Frozen plan](plan.md)

The latest-follower rule in [#278](../../theories/failed/address-memory.md) picked the next marked candidate correctly in **143 of 197** choices, against **115** for the rule that looked up the most similar opening. Giving off-tag callers a fresh identifier in each conversation left **148** choices, with **108** correct for the latest follower and **89** for similar openings. On those same 148 choices the original rules gave 108 and 84. The off-tag numbers affected the evidence behind the comparison and reduced the margin. The latest-follower rule still won on each scored date.

The original program looks back 30 seconds for two possible followers. To find occasions when either of them followed the same caller, it searches the entire file. [#2595](../../theories/current/one-name.md) found that off-tag numbers begin again in each conversation on 2 March 2015. We changed which rows can share an off-tag identity while keeping the wearer, the cue at click three, all mark times and the eight-second follow-up fixed.

## Same choices and lost choices

| Scope and sample | Choices | Similar opening | Recent candidate | Latest follower | Frequent follower |
| --- | ---: | ---: | ---: | ---: | ---: |
| Published | 197 | 115 | 113 | 143 | 131 |
| Published on the choices kept by both | 148 | 84 | 95 | 108 | 95 |
| Off-tag numbers within conversations | 148 | 89 | 95 | 108 | 95 |
| All roles within conversations | 148 | 89 | 95 | 108 | 93 |
| Choices lost when off-tag numbers were scoped | 49 | 31 | 18 | 35 | 36 |

There were no newly eligible choices. The latest-follower comparison lost 49 choices, of which 48 no longer had historical examples for both candidates. On these 48 lost choices the original latest rule scored 34, against 30 for similar openings. In the remaining case the observed mark was no longer from either candidate. On the 148 shared choices both candidate rows stayed the same. The historical pair selected by the latest rule stayed the same on all 148. Opening similarity selected a different historical pair on 28 choices, and its hit or miss changed on 11, with eight improvements and three new misses. On each of those 28 changes the old similar pair compared an off-tag number across a boundary, on the caller side in six, on the follower side in eight and on both sides in 14.

The pooled latest-minus-similar margin went from 14.21 to 12.84 percentage points, and the equal-date margin went from 51.30 to 50.57 points. Twelve of 999 sets of displaced cuts gave a pooled margin as small or smaller. Each used the same number and circular spacing of boundaries within each affected file. This descriptive comparison meets the plan's criterion for a scope-dependent reduction. The smaller margin comes from losing four more latest-rule hits than similarity hits and from gaining five similarity hits on the shared choices. These counts retain all of the latest rule's observed failures.

## Coverage

| Date | Choices before → after | Similar before → after | Latest before → after |
| --- | ---: | ---: | ---: |
| 2015-03-02 | 180 → 131 | 110 → 84 | 129 → 94 |
| 2015-03-19 | 7 → 7 | 1 → 1 | 5 → 5 |
| 2015-03-26 | 8 → 8 | 4 → 4 | 7 → 7 |
| 2015-03-31 | 2 → 2 | 0 → 0 | 2 → 2 |

The three April 2014 development dates supplied no eligible choices. Every changed result came from 2 March 2015. Omitting it leaves latest 14 and similar 5 of 17. The 180 original choices were concentrated on one date and do not measure accuracy in another encounter.

Of 846 S01 rows in the affected files, 838 joined directly to a retagged conversation, seven were bracketed by direct matches in the same conversation and one off-tag row stayed unlinked. On shared choices with known scopes in the consulted rows, the original and scoped comparisons were 105 versus 82 and 105 versus 85, respectively, on 144 choices. The result depends on the supplied conversation marks and on the roles recorded within them. A file can omit calls, and a recorder's marks cannot identify a receiver or establish that it heard a cue. A behavioral test needs separate encounters with independently assigned callers and followers, continuous coverage and direct arrival evidence.

## Replay

Use the pinned [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue CSV from Sharma et al. and the Dominica Sperm Whale Project, and the [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged CSV from Assayag et al. and DSWP. Both hashes are in the plan and scripts. Pass the input filenames as arguments and choose any local path outside the checkout for the optional case audit.

```sh
python -I experiments/recheck-follower-memory/score.py DIALOGUES.csv RETAG.csv --cases LOCAL_CASES.csv
python -I experiments/recheck-follower-memory/check.py DIALOGUES.csv RETAG.csv LOCAL_CASES.csv
```

OpenAI Codex wrote the replay and independently reimplemented the scope join, the forecast by reverse search and the displaced cuts. The two implementations agree on all 345 scored case records, including their candidates, historical pairs and hits, and on the placebo rank and range. Both commands require Python 3.11 or later and the standard library. Run the checker with only the two raw input filenames to check the counts without a case file. The scorer reports the date counts, eligibility exclusions and all comparison outcomes. The case file records changed choices and misses locally. No source tables or per-case records are published.
