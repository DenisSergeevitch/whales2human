# Few overlaps between ship surveys and bottom stations

**No joint group at the planned tolerance.** A sighting near a vessel
detection and a bottom report near that group would be necessary even
to propose a three-way comparison. Our [test](plan.md) fails on each
cruise. Very little of the track was covered under these assumptions.

| 30 min, 10 km | Winter | Spring |
| --- | ---: | ---: |
| Acoustic records / distinct timestamps / dates | 180 / 178 / 15 | 221 / 219 / 17 |
| Visual records retained / all species | 8 / 64 | 49 / 189 |
| Acoustic groups anchored on first point | 88 | 77 |
| Connected acoustic groups alone | 72 | 67 |
| Groups with acoustics after visual links | 72 | 64 |
| Also linked to a visual report | 3 | 10 |
| Also near any reported bottom bin | 2 | 0 |
| Near a positive bottom bin | 2 | 0 |
| Visual and positive bottom together | 0 | 0 |

Both winter positives came from the five-minute records. No ADEON bin
intersected a primary window. Missing or non-finite reports give no
coverage. The records supply no common effort denominator. Neither the
401 detections nor the connected groups count distinct whales.

## What changes the answer?

* At 15 min and 5 km the acoustic-only counts are 108 and 94, or 115 and
  107 using the first point of each group as anchor. At 60 min and 20 km
  they are 50 and 50, or 65 and 60 anchored. Visual points can bridge groups.
* At 60 min and 20 km, one of 49 combined spring groups with acoustics
  touches both other systems. Moving the two vessel series together by
  either +1 or −1 day gives **two** such groups each time. Extending just
  the station radius to 50 km gives 15 winter groups with coverage (seven
  positive) and six in spring (two positive). A wider search cannot
  establish that the instruments recorded the same animal.
* Visual eventTime carries Z. Adding five hours in winter and four in
  spring to eventDate reproduces its time of day. We grant UTC to the
  unzoned acoustic time. Adding four or five hours there instead changes
  the primary visual counts from three to zero in winter and from ten
  to two or one in spring. No primary joint match appears.
* In [the full grid](result.txt) the plain day column shifts visual times
  by that amount and queries stations with the opposite acoustic shift.
  This is equivalent to moving acoustic times alone against the others.
  At ±1 and ±7 days no primary visual links survive on the granted clock.
  The additional `vessel-shift` rows move both vessel streams together
  while keeping their own links fixed. Shifts diagnose ambiguity and do
  not supply a null distribution.

## Inputs and replay

Oliver Boisseau, Marine Conservation Research International (2025).
R/V Song of the Whale, NMFS permit 14809. OBIS-SEAMAP via GBIF.
Winter [acoustic detections](https://doi.org/10.82144/8f8fac5e) and
[visual sightings](https://doi.org/10.82144/d6502547), spring
[acoustic detections](https://doi.org/10.82144/46f8b3e8) and
[visual sightings](https://doi.org/10.82144/67657910). CC BY-NC 4.0.
[Source register](../../SOURCES.md#smaps19-maps-2019-marine-surveys).
We selected species-level detected occurrences. The download reads the
seven pinned GBIF fields and checks complete pagination. Live records
may change. Keep the private cache outside the repository.

For seven ADEON locations use Warren, Miksis-Olds and Lawrence,
[EN626 Table 2, p. 5](https://adeon.unh.edu/sites/default/files/user-uploads/EN626.Cruise.Report.Final.pdf#page=5),
November 2018 estimated bottom positions. Use validated hourly 0 or 1
entries from Martin and Miksis-Olds (2021),
[ADEON](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0.
Following [T-2808](https://github.com/DenisSergeevitch/whales2human/pull/2808)
use Cohen, Frasier, Baumann-Pickering and Hildebrand,
[deployment table](https://doi.org/10.1371/journal.pone.0264988) and
[five-minute data](https://zenodo.org/records/10017459) for 11 stations.
Grant full deployment boundary days and stop after April 2019.
Treat each reported time as the start of a half-open bin. No reserved
response outcomes were used.

Python 3.12, NumPy 2.3.5 and SciPy 1.16.3 at repository root, with
`D` set to an external directory.

```sh
python -I experiments/maps-contacts/fetch.py "$D"
python -I experiments/maps-contacts/check.py "$D"
```

[Code](check.py) pins SHA-256 values, checks reconstructed times and
finite coordinates, compares graph labels with independent reachability
and verifies time searches by direct scans. The first timestamp parser
failed on single-digit hours in the worksheets. Explicit parsing fixed
the failure. A clean replay reproduced the output. This yields missingness
scenarios only. A lack of nearby reports cannot calibrate a tag miss rate.
