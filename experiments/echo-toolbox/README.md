# T-4284 · Echo toolbox: comparison tables

[Result](../../theories/current/echo-toolbox.md) · [Plan](plan.md) · [The program](../echo-forensics/tool/README.md) · [How to use it](../echo-forensics/how-to.md)

```sh
python3 -I experiments/echo-toolbox/check.py                                  # every number below, standard library, 1 s
cd experiments/echo-forensics/tool && cargo test --release                    # 28 tests on made sound and tables, Rust 1.80 or later
```

| File | What it is |
| --- | --- |
| [check-calls.csv](check-calls.csv) | 519 calls: found by the scored rule of T-3791 or not, the word that `check` gives now, delay and p |
| [check-gates.csv](check-gates.csv) | the control of each collection: looks moved by -4 and +4 s at calls whose clicks stand 6 dB or more above the sound, how many have p < .01, and what the plan asked. The replay says "MISSED" if one of the three is not as asked |
| [mark-collections.csv](mark-collections.csv) | `mark` in Python (T-4250) and in Rust after the repair of the filter, by collection. The first run gave 422 marked, 368 of them shared |
| [ship.csv](ship.csv) | the four ships: strength at the true place against the best of 20 shifted copies, and the median distance error in % with the seabed map, with a flat seabed, and for "always 7.5 km" |

The tables were made from sound and local call lists that are not in this repository.

**Ships.** Four days of the MBARI recorder off Monterey (891 m), 8,000 s each, 2 kHz: 6 June 2021, 2 March, 7 April and 19 April 2023. These were all the ships in our files with 150 m or more, 8 knots or more, within 6 km, and 15 minutes alone at 4 to 10 km. Places from AIS. Stripes at 20 to 100 Hz in blocks of 16 s. A leg is heard if the strength at the true place is above 20 copies moved in time. The distance is then read with the place hidden and the bearing given. A ship passes with a median error of 10% or less, better than a flat seabed and better than always saying 7.5 km. The test passes with 3 of 4 ships; under 3 heard there is no verdict. The rules were written before the download, on our computer. `tool/ship/` holds the seabed, the water and 48 delays of the Python that was scored, for the test of the Rust version.
