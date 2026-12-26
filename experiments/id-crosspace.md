# Other-type pace flags 13 false offers at a cost of 14 correct returns

[Plan](id-crosspace-plan.md) frozen in 52e42a492 after #2333. This is a retrospective S01 follow-up. [#1275](../theories/current/caller-by-type.md) compares names by type. [#1882](../theories/current/file-tempo.md) found shared timing patterns across types within recordings, a potential confound even after date centering. Here previous dates supply challenger names with no history on the target type. The current unit and completed type remain supplied.

## Support

Of 177 unit-date-type cells from 1,508 screened calls, 39 contain several IDNs. Nine same-unit ID pairs counted once per date share at least two types that day, across eight dates. Profiles can use different reference peers on different days. We cannot assume the same recording conditions.

Among 61 calls spanning 15 label–date–type combinations for six labels new to a type, 56 had an other-type pace profile, 42 had full screen coverage and 40 had both. Of the 27 issued false shape offers, just 17 met both conditions on three dates. One additional offer could be screened against other challengers. Eligibility depends exclusively on history. Actual challenger availability enters only the audit. Overall only 49/194 offers could be screened, including 29/161 returns and 2/6 offers on calls from first-time unit labels.

## Consequences on the same 194 offers

| Rule | Correct returns | Wrong returns | First-type errors | New-ID errors | Abstentions |
|---|---:|---:|---:|---:|---:|
| Historical frequency | 86 | 74 | 27 | 5 | 2 |
| Latest eligible day mode | 52 | 86 | 27 | 5 | 24 |
| #2333 shape | 115 | 46 | 27 | 6 | 0 |
| Shape with pace veto | 101 | 40 | 14 | 6 | 33 |

All 621 previous abstentions remain. On the 141 retained returns the frequency and latest rules correctly assign 78 and 38 with one and 23 abstentions. Of 13 intercepted first-type errors, the nearest challenger was actually correct five times. The policy withholds all 13. Ten intercepted cases are 5727 on 12 February 2010 and three are 5561 on 3 March. No fully new ID error is prevented. The six other avoided errors concern enrolled labels.

The planned balance of first-type errors avoided minus correct returns lost is −1. Omitting one evaluation day gives −4 through +2 and omitting one true label gives −4 through +1. Omissions preserve the historical catalogue. The rule fails its criterion. Sparse overlapping references, variable peer composition and clustered queries leave the stability of individual pace unresolved. The [same-peer follow-up](id-pacerevisit.md) found seven pairs across types and dates. Test independently localized pairs with several calls per type on multiple dates.

## Replay

From repository root, use [S01](../SOURCES.md#s01-dominica-dialogues) and the [frozen #2333 calls](https://github.com/alitsvin/whales2human/blob/e265becd7d29554bf51eb0583ac89ba3274ae385/experiments/id-fourblind-calls.csv). Both inputs are hash checked. Python standard library only.

```
python3 -IB experiments/id_crosspace.py ../inputs/S01/DominicaCodas.csv experiments/id-fourblind-calls.csv
```

[Support](id-crosspace-support.csv), [decisions](id-crosspace-results.csv), [strata and exclusions](id-crosspace-summary.csv). The all-row challenger column also includes challenges on previous abstentions. Use the offered row for changes in issued decisions.
