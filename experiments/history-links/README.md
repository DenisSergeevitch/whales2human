# Disputed duplicate cuts erase the last partner row at 96 of 1,527 starts

**The last earlier other-role row changes at 106 of 1,527 starts. In 96 of them no partner row remains.** Switching all disputed deletions changes eligibility at zero starts under the planned ten-call limit and at eight under a post hoc limit of eleven.

T-3852 · @eugeneasib with OpenAI Codex · [frozen plan](plan.md) · [counts](result.txt) · [code](check.py)

A coda is a short click pattern. [T-3074](../../tools/coda-pairs.md) by @lemonleks lists codas recorded on several tags. Its instructions already distinguish a count of physical events from a history on one recorder. This tests the consequence of using the count rule for both jobs. [#3605](https://github.com/DenisSergeevitch/whales2human/pull/3605) kept local histories. [#3840](https://github.com/DenisSergeevitch/whales2human/pull/3840) examined forecasts from paired readings. We score no future coda.

| Date | Starts | Initially no other row | Last changes | Last ten change | Initially eligible | Lost under all deletions |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-29 | 189 | 102 | 7 | 7 | 0 | 0 |
| 2015-03-19 | 254 | 79 | 2 | 8 | 78 | 0 |
| 2015-03-31 | 628 | 132 | 76 | 93 | 89 | 36 |
| 2015-04-01 | 247 | 86 | 21 | 21 | 10 | 4 |
| 2016-05-12 | 209 | 82 | 0 | 0 | 16 | 0 |

Of 3,933 rows, 2,406 lie outside dates with links and no other row failed the field checks. All starts on the five dates stay in the denominator. The switches flag 27 of 461 links for partial matches, unequal counts or repeated clicks. Turning them on increases the set of deleted lines from 431 to 454. The last row changes for 6.94% of starts pooled or 5.02% weighting dates equally. Omitting a date group gives 1.50–6.27% on the equal-date scale. March 31 and April 1 together account for 97 of 106 changes. These are reused recordings and overlapping prefixes. Sampling error across independent whales cannot be estimated here.

## Why the controls differ

- Turning off one link at a time changes the last row at 102 distinct starts. Four more starts need simultaneous changes. For the April 2014 start on CSV line 3648 the earlier other-role line 3641 disappears, leaving none.
- Keeping the first line of each link instead of preferring a row without a repeated click changes the last row at 15 starts, the ten-row suffix at 36 and eligibility at zero.
- Applying all count deletions compared with intact recorder histories changes 292 last rows and removes 40 of 193 length-eligible starts. Eligibility requires at least one prior own completion and ten from one other local role. The pooled ten-row suffix uses all other roles. A length-eligible start need not be scorable in a forecast.

Any subset of switches leaves an ordered subsequence between the two extremes. If the shorter list still ends in the same ten elements, none of those elements can vanish at an intermediate setting. A threshold on retained counts is monotone as well. A backwards scan independently recovered both endpoint states for every start. Direct enumeration of 16 and 4 settings in the two components with partial links agreed at all 45 affected start-component checks. A separate SQLite recount selected the latest earlier row by descending completion, start and line with anti-joins for the two masks and recovered 106 and 292. No scoring rules changed.

## Which recorder loses history?

Following [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3852#issuecomment-8121854764), we traced the 106 changes to 17 deleted lines. The usual fallback drops the larger line number, giving 4 changes on a and 102 on b. Dropping the smaller line instead, while retaining the repeated-click exception, gives 102 on a and 4 on b. File order can create the apparent recorder imbalance.

The largest count from any one other role changes at 124 starts, including 63 with an earlier own completion before the disputed cuts. Requiring an earlier own completion plus at least 8, 9, 10 or 11 partner calls changes eligibility at 1, 0, 0 or 8 starts respectively. Only ten was planned. This check leaves link validity open.

Append `--audit` to the Python command below to run this post hoc check. The default output still matches [result.txt](result.txt).

## Replay and limits

From the root, Python 3.12 standard library. The two input hashes are checked before comparison.

```sh
d=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$d/time.csv"
python -I experiments/history-links/check.py "$d/time.csv"
```

[S19A](../../SOURCES.md#s19a-retagged-deployment) credits the Dominica Sperm Whale Project and the retagged release by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026, aab40e2). See the ledger for terms. Only aggregate checks and line locators are shared. S01 and S06 overlap these dates. No new test date was used.

Keep a physical-event key alongside each recorder's unthinned prefix. Next hide known intervening rows and ask whether the second recorder exposes false neighbours. Echoes, surface gaps, the 091a time skip and local role resets bar a reading as individual memory. Link flags are retrospective. We never use a target's type, assign an animal or infer that it heard a call. The [listener question](../../theories/current/coda-choice-summary.md) stays open.
