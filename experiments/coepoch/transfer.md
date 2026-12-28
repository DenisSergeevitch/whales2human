# A second extraction preserves three shared-control conflicts

[Plan](transfer-plan.md) · [Reader](transfer.py) · [Counts](transfer.csv) · [Original synchronized windows](README.md)

**Coverage rules out the planned majority before track matching.**
Only eight of the 21 test cases are present in the [whale-minutes
catalogue](../../tools/whale-minutes.md). Eleven Georges and two Jordan
cases fall outside the catalogue periods for those devices. Of the eight,
two lose the single-track requirement in the lone recording and one
fails the timing match. Five have two separated company tracks with
pulse measurements for all three tracks. In three, both pulse gaps to
the lone track remain below 0.1 ms. In two, at least one gap fails.

These three surviving conflicts involve three distinct company pairs
on three group-dates, one each in Northeast Channel 2023, Northeast
Channel 2024 and Georges 2023. They warrant abstaining from a shared
identity if each pair represents two animals. The other 18 cases include
16 for which this check cannot score both gaps. Absence of coverage
cannot clear a disputed assignment.

| Cumulative filter | Test links | Test cases | Development links | Development cases |
|---|---:|---:|---:|---:|
| Original | 407 | 21 | 196 | 29 |
| Recording and quality | 153 | 8 | 196 | 29 |
| Exactly one new lone track | 134 | 6 | 182 | 29 |
| Mutual time match | 106 | 5 | 134 | 12 |
| Common separated minute for cases | 106 | 5 | 134 | 12 |
| All pulse spacings available | 87 | 5 | 110 | 9 |
| Every required gap below 0.1 ms | 78 | 3 | 95 | 3 |

A link compares one company track with one lone track. A case requires
two links to the same lone track. The 78 compatible test links cover
65 company appearances across 45 group-dates. Their compatibility is
conditional on earlier selection by pulse spacing. It gives no estimate
of identification accuracy. Development retained three cases from two
pairs. No recordings were held out for this reanalysis.

## Checks on the interpretation

* [Coverage](avail.md) checks device and timestamp together. Device reuse
  affects 17 of 21 test cases. None of the retrieved cases has an unknown
  day type. The CSV omits empty panels and counts untyped days only for
  retrieved records.
* [Independent enumeration](recount.md) applies mutual time matching
  before the lone-track test. It gives the same counts after both filters.
* [Assignment bounds](bound.md) allow any two distinct company tracks
  in each case, even with no timing constraint. At most three test cases
  can pass, and two pass under every such assignment. Minute bearings
  are [interpolated](https://github.com/DenisSergeevitch/whales2human/blob/a22abeee7232d81ccc30833fad54fabc93708b8d/experiments/whale-minutes/tables.py#L123-L127)
  upstream. Requiring clicks on both tracks in that minute gives the
  same upper count.
* [Rounding](round.md) matters near 0.1 ms. Allowing ±0.005 ms per
  printed value guarantees both matches for two of five measurable
  cases. Two cases are ambiguous and one cannot pass. These are
  casewise bounds. Of 87 measured links, 73 pass throughout and six
  fail throughout. This check covers rounding alone.

## Replay

Follow the [original setup](README.md#replay-from-the-repository-root)
and retain Git commit [a22abeee72](https://github.com/DenisSergeevitch/whales2human/tree/a22abeee7232d81ccc30833fad54fabc93708b8d/experiments/whale-minutes).
Use Python 3.11 from repository root. No click download is needed.
The second extraction by @lemonleks uses related direction and pulse
code on the same [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings)
recordings by UNH and JASCO Applied Sciences, archived at
[NOAA NCEI](https://doi.org/10.25921/3xxc-dy12). We searched the
combined [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and AEON index for exact recording keys. No independent acoustic view
or echo adjudication is available from the minute summaries.

```sh
for check in transfer recount avail bound round
do
  python3 -IB "experiments/coepoch/${check}.py" || exit 1
done
git diff --exit-code -- experiments/coepoch
```
