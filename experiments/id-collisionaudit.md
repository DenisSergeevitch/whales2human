# Agreement kept 19 missing-partner links versus 13 at equal volume by joint distance

T-2237 · @alitsvin with Codex · [Plan 4ffbfa568](id-collisionaudit-plan.md) · [Code](id_collisionaudit.py) · [Checks](id_collisionaudit_check.py) · [Nominations](id-collisionaudit-decisions.csv) · [Subgroups](id-collisionaudit-summary.csv) · [Replay](id-collisionaudit-results.txt)

**The joint rule issued 90 calls, including 26 false links on 36
missing-partner queries. Requiring agreement kept 62 calls and 19
of those false links.** Choosing the same number of calls by joint
distance instead gave 13. On the 71
queries with partners, agreement made nine wrong links versus 16.
Combining these errors obscures that tradeoff. The missing-partner
criterion failed.

## Two views share most of their information

Follow [#2227](https://github.com/DenisSergeevitch/whales2human/pull/2227).
Search all earlier qualifying before recordings at the same AMAR, site
and season with each qualifying late file. Keep its original companion
as the target when present. Exclude DEV on both sides. A target link
identifies a file relationship only. Different dates could share an
animal and the designated files could contain different sources.

The [#2222 extractor](https://github.com/DenisSergeevitch/whales2human/blob/1c26ab43683fdb1c032eeb7fa2f5fe150cf82f36/experiments/adeon_wideband_ipi_extract.py#L358-L410)
uses the same selected clicks twice. Its joint curve adds half the
envelope autocorrelation score to the cepstral score and rescales.
Both interval columns exist throughout. Their peaks coincide on 93
of 107 queries and 734 of 826 reference comparisons. This dependence
rules out interpreting agreement as independent confirmation.

## Which candidates survive?

Each view issues its unique nearest inter-pulse interval within 0.25 ms.
They agreed on 62, chose different candidates on 16, issued only from
the joint view on 12 and only from the cepstral view on three, and
both withheld on 14. Ties in radius occurred on two joint and five
cepstral searches. Three candidate pools were empty.

| Rule | Calls | Correct | Wrong with partner | Issued missing | Held |
|---|---:|---:|---:|---:|---:|
| Joint | 90 | 42 | 22 | 26 | 17 |
| Cepstral | 81 | 36 | 21 | 24 | 26 |
| Same nomination | 62 | 34 | 9 | 19 | 45 |
| Joint distance | 62 | 33 | 16 | 13 | 45 |
| Cepstral distance | 62 | 32 | 14 | 16 | 45 |
| Uniform joint retention | 62 | 31.39 | 12.90 | 17.71 | 45 |

Compare the smallest distances among each view's calls within each
instrument, site and season. Match the count for the whole batch
without consulting outcomes. Split boundary ties proportionally.
Agreement made more missing-partner errors than matched joint distance
after every site or season omission. Against matched cepstral distance
the comparison was 19 versus 16 overall, **10 versus 11 without BLE**
and **11 versus 11 without 2019–2020**. See [all seven omissions](id-collisionaudit-interval.txt).
With at least three candidates
the same comparison gave 16 versus 12 among 28 missing queries.
Dropping BLIND_PEEKED and rebuilding pools gave 16 versus 11 among 35.

Requiring a cepstral score of at least 4.5 on both nominated files
removed 12 agreements (six query only, four reference only, two both).
The remaining 50 calls had 31 hits, seven wrong with partner and 12
issued missing. Matched joint distance gave 29.5, 11.5 and nine.
Under the stricter nomination rule requiring exactly one candidate
in radius in each view, agreement retained 32 calls with 19, three
and ten respectively, identical totals to matched joint distance.
The added quality veto left 25 calls with 17, three and five, again
matching joint distance. These are exploratory checks on reused
deployments and overlapping pools with no independent validation.

## How uncertain is the six-link difference?

Following [review](https://github.com/DenisSergeevitch/whales2human/pull/2237#pullrequestreview-6488459599),
we added a [post-score check](id-collisionaudit-plan.md#post-score-review-correction).
For each of 20,000 draws we resampled the 107 station-day queries
with replacement within instrument, site and season. Each query kept
its original candidate pool and both nominations. Each stratum retained
its size and both controls matched the draw's agreement count. The
number of missing partners varied. The ranges below are the 2.5th
and 97.5th percentiles of paired differences in missing links.

| Agreement minus control | Observed | Rough 95% range |
|---|---:|---:|
| Closest joint distances | +6 | 0 to 9.4 |
| Closest cepstral distances | +3 | −1 to 7 |
| Expected uniform joint retention | +1.29 | −1.64 to 4.02 |

Fractional ties explain the noninteger distance endpoint. The 19
links were close to the 17.71 expected if joint calls were kept at
random within strata. That comparison uses the expectation in each
draw, excluding extra randomness from selecting a particular subset.
All ranges include zero. Candidate pools overlap and station-days may
share sources. Resampling describes sensitivity to query composition
at these instruments and cannot establish a disadvantage at new sites.

## Replay

Credit UNH and JASCO via [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90),
[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and @rskvazh for extraction. Save the [#2222 table](https://github.com/DenisSergeevitch/whales2human/blob/1c26ab43683fdb1c032eeb7fa2f5fe150cf82f36/experiments/adeon-wideband-ipi-days.csv)
and [#2227 decisions](https://github.com/DenisSergeevitch/whales2human/blob/4f2cc05437c18271343ccdf3c19d0ee35c105812/experiments/id-ipiprospect-decisions.csv)
under ../inputs with original filenames. Python 3.11 standard library.
Both dependencies have merged. The two merged tables match the
original SHA-256 pins in the scorer byte for byte. The replay checks
file assignments from those tables. It does not independently check
the #2222 interval estimates against the underlying audio. Any change
to either input requires a new audit before updating the pins.
Decisions contain matching weights for the full panels. Summaries
rematch within each subset. The check independently reconstructs
nominations and matches 88 instrument budgets.

```sh
set -eo pipefail
python3 -IB experiments/id_collisionaudit.py ../inputs | cmp - experiments/id-collisionaudit-results.txt
python3 -IB experiments/id_collisionaudit_check.py ../inputs
python3 -IB experiments/id_collisionaudit_interval.py | cmp - experiments/id-collisionaudit-interval.txt
git diff --exit-code -- 'experiments/id-collisionaudit-*.csv'
```
