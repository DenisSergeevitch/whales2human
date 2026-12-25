# Most preceding callers could not be checked on the companion tag

[T-1013](../theories/current/age-spectrum.md) · [#1013](https://github.com/DenisSergeevitch/whales2human/pull/1013) · Exploratory coverage audit by @alitsvin with Codex, 2026-12-21.
[Plan 30e6d460](age-spectrum-plan.md). Codex implemented the audit and a separate agent checked the links. The question is whether an adult
changes sound spectrum after a younger whale's call. A reply is only a
marked sequence. A shared recorder or a tag on a nearby calf cannot tell
us whom a call was meant for.

## Why these deployments

[Tønnesen et al. Table 1](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/09/tonnesen-et-al-2018.pdf#page=5)
gives deployment ages and sex ([S196T](../SOURCES.md#s196t-tag-inventory),
[May assignments](../SOURCES.md#s-t18-tag-wearers)). Jocasta and calf J were tagged on 12 May 2016.
None of the 157 multi-click rows from J's tag in [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment)
has a focal label. See also [the clock audit](../theories/current/calf-stay.md).
Tweak is a juvenile male. Pinchy is an adult female. S19A places both in unit F and Fork in U. Fork was tagged both on
19 March with Tweak and on 31 March with adult Pinchy in 2015.
The earlier [recipient check](../theories/current/recipient-sex.md)
studied Fork as the preceding caller. Here Fork follows the other series.

## Coverage before any comparison of spectral categories

Recompute [#244](../theories/failed/vowel-move.md) offsets from common
calls. Require a different local role immediately before the adult,
0.3 to 5 seconds from its last click to the adult start within one REC.
Require a unique match in both directions to a credited wearer call on
the companion's tag. See the plan for timing and quality screens.
Apply [S06](../SOURCES.md#s06-depth-and-posture) release guards from recipient_turn.py where available.
Count available categories in [Beguš et al. S58B](../SOURCES.md#s58b-spectral-labels)
without comparing their values by age.

| Adult / possible companion | Claimed | Valid | After another role | Timed | Hand / automatic labels on timed | Companion linked |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fork / Tweak | 70 | 70 | 47 | 21 | 21 / 19 | 0 |
| Fork / Pinchy | 40 | 32 | 12 | 5 | 5 / 5 | 1 |
| Jocasta / J | 31 | 31 | 9 | 3 | 3 / 3 | cannot link |

**The plan already failed before checking identity.** The 24 possible
click-count and duration pairings (24 hand labels available on both sides,
23 automatic) use just 11 Fork calls on March 19 and four on March 31.
At most **four disjoint pairs** could exist. The plan required ten with
both labels and three independent dates per age class. Each class had one.

### Where annotation runs out

Project the preceding onset to the companion clock (offsets −2466.8383,
+1449.715 and −109.238 s in table order). These post hoc categories
partition timed candidates. A nearby row starts within 5 s. A long gap
spans at least 600 s between consecutive marked starts with no nearby
row. These diagnostics leave the planned 0.5 s and 2 ms tests unchanged.

| Companion | Before tag zero | Long gap | After last mark | Other without nearby row | Nearby, no link | Linked |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Tweak 078c | 9 | 7 | 0 | 3 | 2 | 0 |
| Pinchy 090a | 0 | 4 | 0 | 0 | 0 | 1 |
| J 133b | 0 | 0 | 3 | 0 | 0 | cannot link |

Most preceding callers could not be checked. On 078c nine projections
precede zero (−1596 to −1510 s), seven lie between rows 1507 and 1508
(20,268 s), and only two of the remaining five have nearby marks
(Fork returns 1361 and 1380). On 090a returns 2297, 2307, 2309 and
2311 follow projections between rows 2028 and 2029 (2,777 s).
All three Jocasta cases project past J's last mark and 133b has no
wearer credits. Missing marks establish neither silence nor a different
caller. No cross-date pairing has two linked predecessors.

**Post hoc checks from review.** Even allowing 1 s onset error and
5 ms per interval at equal click count gives no counterpart on 078c.
Row 1379 has a 5.9 µs interval, possibly a duplicate mark. Omitting
only that interval aligns all six remaining gaps to 078c row 1485
(maximum error 0.1847 ms, onset residual +0.0151 s). Its credit to
local role 2 points away from Tweak. We retained the original row
for all counts.

Pinchy row 2078 matches 2363 on
Fork's recorder, followed by 2364 after 0.35037 s. The clock residual
is 0.0865 s. A separate read-only subagent recount of Fork's two dates
using rounded offsets found the same 21 and 5 candidates and sole link.
Tweak rows 1474–1476 matched 1333–1335. The next Fork series, 1336,
falls in another recording over 18 s after the preceding onset.
Rows are S19A lines including the header.

**Insufficient evidence.** Even perfect attribution would leave age
confounded with sex, date, companion and recording conditions. No spectral
effect was estimated. Seek repeated dates for the same adult with
independently localized replies from multiple known-age animals and a
stable receiver. Keep first-year calves separate from juveniles.

## Replay

From the repository root, use Python 3.11 with NumPy 2.3.5 and SciPy
1.17.1. The source ledger links original researchers and terms.
No input data are redistributed. The first run stopped before counting
because vowel_move.py uses a different path for S19A. The script now
uses masked.py for that checksum and vowel_move.py for both S58B files.

```sh
D="$PWD/../inputs"
mkdir -p "$D/Assayag" "$D/S58B"
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/Assayag/roles.csv"
for f in codamd.csv codasp.csv; do
    curl -fsSL "https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/$f" -o "$D/S58B/$f"
done
python -IB experiments/age_spectrum.py "$D"
```
