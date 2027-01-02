# The same three sample times survive all six tilts

[Plan](tilt-plan.md) · [Code](tilt.py) · [Counts by tilt](tilt.csv)

All nine test recordings retained a pair separated by ≥15° at three
consecutive centres 30 seconds apart under each of the six 10° vertical
perturbations. Even requiring one common triple of times across the
original and all six settings gave **21/21 cases and 9/9 company pairs**.
The planned majority check passed.

| Panel | Cases | Company pairs | Recordings | Missing recording × tilt |
|---|---:|---:|---:|---:|
| Spent test | 21/21 | 9/9 | 9/9 | 0/54 |
| 2022 development | 26/29 | 12/14 | 10/11 | 0/66 |

The counts are identical for each individual tilt, all six allowing
different qualifying triples and all six at common centres. The three
unsupported development cases lacked a qualifying original triple.
[far.py](../adeon/far.py#L155-L194) exports perturbed tracks only
for multi-track outcomes. Missing exports would be unknown, but none
were missing here. The CSV's incomplete column counts unavailable
outputs regardless of other failures.

A replacement pair could qualify in a perturbed recording. Track
numbers are local to each setting. These are repeated analyses of
the same sound. They cannot establish persistence of individual
tracks, independent sources or new encounters.

Use the [#3130 replay and source credits](../recheck-company-identity/plan.md)
for UNH and JASCO's S-AEON recordings archived at NOAA NCEI and
@abarsegov's derived tables. From the repository with pinned Git
history run `python3 -IB experiments/coepoch/tilt.py`.
