# The catalogue already filters delayed copies

[Plan](lag-plan.md) · [Code](lag.py) · [Counts and omissions](lag.csv) · [Parent](transfer.md)

**A negative timing check on these tracks cannot rule out echoes.**
The catalogue removes detected surface echoes before tracking. It
also [rejects overlapping tracks](https://github.com/DenisSergeevitch/whales2human/blob/a22abeee7232d81ccc30833fad54fabc93708b8d/experiments/whale-minutes/tables.py#L66-L72)
when at least a quarter of clicks in a qualifying window fit a narrow
delay band in either direction. We recognized this second selection
step after scoring. It uses the whole recording, including the later
times reserved for evaluating our delay. The holdout applies only to
our fit.

## What the delay check found

Of three [shared conflicts at printed precision](transfer.md), two had
enough assigned clicks on both tracks in each half of their common
span. The [third](lagcheck.md) had seven clicks on one track in the
first half, below the required 20. Export preserved all 250 assigned
clicks for this pair.

Fitting a fixed delay on the first half predicted at most **one of 89**
clicks on the shorter stream in the second half of an eligible test
conflict. Neither beat all 19 time rotations. Neither met the 50%
threshold in training either. No flag appeared in seven other eligible
test pairs or 16 development pairs. The [independent replay](lagind.md)
matched the primary digest of counts, chosen delays and rotation maxima
on all 25 eligible pairs. The seven context pairs lack a mapped shared
case. They have no verified identities.

## Why this cannot clear a disputed assignment

[Injecting a 250 ms copy](lagplant.md) after selection detected both
eligible test copies and all seven development copies. Adding 2 ms
Gaussian jitter retained those results. At 10 ms it lost every copy.
A [post-result simulation](lagscreen-plan.md) of the upstream screen
on those same streams would reject **all nine exact pairs** and every
other flagged plant. Neither shuffled-gap test foil triggered a flag.
The [simulation](lagscreen.py) agreed with the pinned copy_share function
on all 63 observed or modified inputs. [Full counts](lagscreen.csv).
The screen acts on simulated pairs here. The original discarded tracks
and detector history are unavailable in these exports.

A [linear delay search](lagdrift.md) also missed all nine artificial
drifting copies. Several slopes fit every first-half click. The chosen
line missed every second-half click, while the planted parameters
recovered all of them. A future test should retain the full set of
equally good slopes and measure how far their predictions diverge.
Independent source evidence would still require an additional view.

## Replay

Use the [transfer setup](transfer.md#replay) with Python 3.11, NumPy
2.3.5 and DuckDB 1.2.2. From the [whale-minutes release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
download the four [listed files and verify their hashes](lag-inputs.txt)
in a directory outside the repository. Set INPUTS to that directory.
Run from the repository root.

```sh
for check in lag lagind lagcheck lagplant lagdrift lagscreen
do
  python3 -IB "experiments/coepoch/${check}.py" "$INPUTS" || exit 1
done
git diff --exit-code -- experiments/coepoch
```

These are derived clicks from [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings),
University of New Hampshire and JASCO Applied Sciences via NOAA NCEI.
Credit @lemonleks for #2986, @abarsegov for the track and copy procedures
and @SeiOkami for the original conflict audit. No individual click rows
are redistributed. No new encounter, caller or behavior is inferred.
