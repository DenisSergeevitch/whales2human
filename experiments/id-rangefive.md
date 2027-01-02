# The five-receiver replay loses one reference before any omission

[Plan](id-rangefive-plan.md) · [Code](id_rangefive.py) · [Support](id-rangefive-support.csv) · [Decisions](id-rangefive.csv)

**Only nine of the ten originally counted sequences retained qualifying
timing references.** Rebuilding with all five receivers from public
millisecond arrival times gave five distinct microphone-reference pairs
instead of six. Every rule retained its original outcome category and
hidden-reference declaration status on all nine common sequences.
The apparent drop from three to two two-echo substitutions therefore
comes entirely from losing one sequence.

| Five-receiver rule | Correct | Wrong | Held | Issued after hiding |
|---|---:|---:|---:|---:|
| Both echoes | 5 | 0 | 4 | 2 |
| Surface only | 1 | 1 | 7 | 2 |
| Lowest two-echo error | 8 | 1 | 0 | 9 |
| Most supported minutes | 3 | 4 | 2 | 8 |

All 18 signal-eligible sequences among 19 retained competitors. The
total number of candidate instances stayed at 76. The [published
baseline](id-rangeselect.md) and this replay each had seven tracks,
but the replay had 96 fixes versus 103. All eight real chains cleared
twice the largest shifted score (7.805). Rounding the rebuilt positions
to 0.1 m gave zero exact time-and-position rows in common. Each rebuilt
fix had at least one original fix at its time. The median distance to
the nearest such position was 1.776 m and the largest was 6,845.542 m.
A separate run of [place.tracks](measured-whales/place.py) reproduced
the rounded geometry counts and both distances.
This directed comparison allows reuse and does not assign corresponding
tracks. The maximum can reflect a different track being present.

Using full refined coordinates instead gave the same decision counts
and common-row outcomes. In the CSV, common restricts to sequences counted
in both panels, competing requires ≥2 eligible candidates, and change
compares correct, wrong or held relative to each fit's own reference.
No track numbers are matched between fits.

Exact reconstruction failed. Arrival precision, numerical implementation
and discrete track selection could all contribute. The five-receiver
control alone cannot separate them. Compare [receiver omissions](id-rangeout-plan.md)
against this baseline as well as the published original. One shared
recording cannot validate independent animal identities.

## Replay

Credit NAVSEA Newport and AUTEC, the Monaco workshop and NOAA for
[SMONACO](../SOURCES.md#smonaco-bahamas-workshop-recordings), @abarsegov
for the [tracker](adeon/bahamas.py) and @Tenischev for the
[#3251 tables and procedure](../theories/current/measured-whales.md).
Use the committed tables with NumPy 2.3.5 and SciPy 1.17.1. No audio
or local trajectory file is needed.

```sh
python3 -IB experiments/id_rangefive.py
```
