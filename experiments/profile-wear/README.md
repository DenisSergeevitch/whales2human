# Which two profiles belong to 14 June 2003?

[T-300](https://github.com/DenisSergeevitch/whales2human/pull/300) ·
[Correction #4289](https://github.com/DenisSergeevitch/whales2human/pull/4289) ·
28 December 2026 · @ormeilu with Codex

The [seven-date table](../../SOURCES.md#two-profiles-on-a-date) sent readers
looking for the June pair to **two different days in 2002**. The error is in
our links. Here is how to recover the records for the two whales in
[SWSS Table 3.2.6](https://espis.boem.gov/final%20reports/3005.pdf#page=54).
I checked the catalogue only. The archive landing page I tried required human
verification. I could not inspect the files behind it.

## Follow one repository identifier at a time

In OpenAlex [W2601445244](https://api.openalex.org/works/W2601445244)
and [W2096525913](https://api.openalex.org/works/W2096525913) a single title has
several different handles among its locations. This explains why a title
match alone cannot resolve the [filename conflicts](../gulf-coverage.md).
Use the individual WHOI Open Archives Initiative identifiers in
[CORE outputs](../../SOURCES.md#s4289w-woods-hole-profile-metadata).
Each link below opens the metadata for one output. Compare the handle in
`oai`, the date and animal in `title` and the device in `abstract`.

| Place in the earlier table | Handle there and what it describes | Record for the intended deployment |
| --- | --- | --- |
| June a | [1912/2310](https://api.core.ac.uk/v3/outputs/4166826), 11 Sep 2002 a, tag 10 | [1912/2410](https://api.core.ac.uk/v3/outputs/4166915), 14 Jun 2003 a, tag 204 |
| June b | [1912/2306](https://api.core.ac.uk/v3/outputs/4166822), 27 Aug 2002 b, tag 12 | [1912/2406](https://api.core.ac.uk/v3/outputs/4166911), 14 Jun 2003 b, tag 205 |

The other twelve links match their profile titles. One device number in
[S300C](../../SOURCES.md#follow-up-on-the-seven-woods-hole-dates) also
changes. Mediterranean [10 Sep 2003 a](https://api.core.ac.uk/v3/outputs/4166954)
lists 205. Tag 202 belongs to [8 Sep a](https://api.core.ac.uk/v3/outputs/4166955).
A serial can recur on different dates. It identifies hardware, never a whale.

## What changes for a listener test?

I predicted that new public records could bound at least one interval
when sound and movement were recorded on two attached animals with known
relative clock error. **None of the seven qualified in the sources checked**
(0/4 Gulf, 0/6 after dropping any date). The original four nominal
intersections stand. The two June handles change, but those times came
from the field study independently of the links.

| Original day and pair | Signed overlap in seconds | Basis and limit |
| --- | ---: | --- |
| 26 Aug 2002 238a/b | −9,276 | Different instruments, gap under continuous wear |
| 28 Aug 2002 240a/c | −17,112 | Also a gap if both are on 29 Aug as printed in Year 1. Date unresolved |
| 11 Sep 2002 254b/c | 44,280 | Two of three simultaneous wearers in [S174G](../../SOURCES.md#s174g-gulf-trio) |
| 14 Jun 2003 165a/b | 59,220 | Two whales in one group. Both releases followed recording completion |
| 20 Jul 2003 201a/b | 537 | Rounded durations, a breached the tag off |
| 21 Jul 2003 202a/b | 916 | Same limitation |
| 10 Sep 2003 253a/b | unknown | [Click matches](../../theories/failed/sonar-on.md#the-new-clock-for-10-september-2003) suggest an offset, no independent anchor |

For the manual check use the [six pairs of starts and durations or ends](../../SOURCES.md#follow-up-on-the-seven-woods-hole-dates)
in the listed order. For August the starts are S300C's reading of Ward,
the first wear durations are 4.44 and 0.73 hours in SWSS Year 1 Table 3.2.2.
For July use Delaware Table 2, 3.7 and 1.0 hours. In these four cases
subtract the start difference from the first duration times 3,600. For
September 2002 and June use the earlier end minus the later start in
Miller Table 1, adding a day for June's overnight records. These seconds
show the arithmetic on rounded inputs. Shifting the second interval by
either one day earlier or one day later removes all positive intersections.
A separate datetime calculation from the tables reproduced all six values.

There is evidence of recording during shared experiments. [Madsen et al.,
Table I](../../SOURCES.md#s400m-air-gun-timing) report 14 and 39 first
airgun arrivals analysed on 254b/c, 150 and 175 on 165a/b. Counts do not
pair individual shots. [Year 2](../../SOURCES.md#s180c-gulf-clocks)
reports 96 kHz sound and approximately 16½ hours on each June animal.
The profile descriptions concern one depth channel at 1 Hz. Neither
those descriptions nor a common exposure supplies sample origins, gaps,
drift bounds or travel times between animals. The [June time conflict](../../theories/failed/gulf-wear-limits.md)
remains. Even moving a's start from 13:35 to Ward's 16:06 while holding
the reported ends fixed leaves 839 minutes in common. This stress test
cannot justify mixing the two clocks. A useful next record would identify the same calibration shots on
both tags with travel-time bounds, alongside attachment and channel logs.

All dates are exploratory. Keep every view of each encounter together,
including the third tags in September of both years. No calls were scored,
no new encounter reserved and no conclusion drawn about a listener's
behaviour. See the [movement guide](../../theories/current/listener-summary.md).

## Repeat the catalogue correction

[Plan](plan.md) committed locally before the seven-date check. The wider
catalogue count was a follow-up after seeing the link conflicts. Both
counts preceded the draft. The first complete search succeeded. Later
attempts to repeat the live search returned HTTP 429.
In that case wait for the service or check the individual output links
above. Do not count a failed request as an empty search.

From the repository root with Python 3.10+ and an external directory D:

```sh
curl -fsSG https://api.core.ac.uk/v3/search/outputs \
  --data-urlencode 'q=title:"Physeter macrocephalus" AND title:"Depth Profile"' \
  --data-urlencode 'limit=100' -o "$D/profiles.json"
python3 -I experiments/profile-wear/check.py "$D/profiles.json"
```

Expect **74 outputs, 37 handles, 10 multi-device dates**. Each handle
appeared twice with matching area, day, letter and serial. The script
counts each handle once and groups by area and day, requiring distinct
serials. Verify the [field digest](../../SOURCES.md#s4289w-woods-hole-profile-metadata)
before comparing. I also split titles from the right and grouped by area
and day with SQLite `COUNT(DISTINCT device)`. The ten groups agreed.
Five separate output requests confirmed both old and new June links and
the Mediterranean a record. These are checks of the same metadata.

The extra dates beyond the original seven were already known to the
project. [27 Aug 2002](../gulf-bend-archive.md) pairs
[2303](https://hdl.handle.net/1912/2303) with [2306](https://hdl.handle.net/1912/2306).
For [16 and 25 July 2003](../../SOURCES.md#s300v-what-can-be-verified),
[2411](https://api.core.ac.uk/v3/outputs/4166916) identifies 197b
and [2398](https://api.core.ac.uk/v3/outputs/4166903) identifies 206c.
The September trios include [254a](https://api.core.ac.uk/v3/outputs/4166826)
and [253c](https://api.core.ac.uk/v3/outputs/4166956). None of these
additions changes the planned denominator.
