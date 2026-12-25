# T-2732 · Weekends, magnetic storms and thunder in the Gulf

Page: [Weekends, magnetic storms and thunder](../../theories/failed/gulf-calendar.md) · Plans: [week and storms](plan.md), [storms at 16 recorders](plan-storms.md), [thunder](../thunder/plan.md)

Inputs, none republished:

- The archive of [S397G](../../SOURCES.md#s397g-gulf-click-classes), 679,593,297 bytes. `hours.py` reads all 218 XML files and finds 1,639,263 bins, 311,217 of them with clicks and recording time.
- `kp.txt`, the Kp file of GFZ in the version named in [SOURCES.md](../../SOURCES.md) for T-1481, SHA-256 `57cb12b589b7c1d2755a122e341dae583cf5731932d12c0258a5020eb834ae46`.
- `GoMexSpermWhalePresence-2010-2012_wNA.csv` of [S2732C](../../SOURCES.md#s2732c-sixteen-recorders-of-cornell-in-the-gulf).
- `nldn-tiles-2010.csv.gz` to `2017` of [S2732L](../../SOURCES.md#s2732l-daily-lightning-counts).

Python 3 with NumPy. Each command takes under a minute.

```sh
python3 -I hours.py R4.x267.180.0012.zip hours.csv
python3 -I score.py hours.csv kp.txt --control
python3 -I score.py hours.csv kp.txt --real
python3 -I cornell.py GoMexSpermWhalePresence-2010-2012_wNA.csv
python3 -I storms16.py GoMexSpermWhalePresence-2010-2012_wNA.csv kp.txt --real
python3 -I ../thunder/near.py near.csv nldn-tiles-201[0-7].csv.gz
python3 -I ../thunder/score.py hours.csv near.csv --control --real
python3 -I check.py hours.csv kp.txt near.csv
```

`check.py` was corrected on 25 December 2026. Its first version laid whale days from 06:00 UTC over Kp and lightning days from 00:00 UTC. It now uses UTC days for both and local days (UTC-6) for the weekend only. The lines marked WITHDRAWN in its output repeat the first version. `score.py`, `storms16.py` and `thunder/score.py` are unchanged. The first and the last use UTC days on both sides. The Cornell table behind `storms16.py` does not state its time zone.

Expected: [control](results/control.txt), [week and storms](results/real.txt), [weekends at 16 recorders](results/cornell.txt), [storms at 16 recorders](results/storms16.txt), [second program](results/check.txt), [thunder](../thunder/results/score.txt).
