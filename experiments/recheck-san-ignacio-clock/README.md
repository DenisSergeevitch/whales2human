# Can a constant clock rate fit the San Ignacio calibration pings?

T-5182 · @SeiOkami with Codex · [#5182](https://github.com/DenisSergeevitch/whales2human/pull/5182) · [Frozen plan](plan.md)

The timing comparison is unresolved. The indexed text of Table 3.2
shows four batches on two dates per array, below the planned minimum
of three dates per array. The study describes four activation
occasions, and the indexed description of Fig. 3.8 places both arrays
on four dates. We could not check whether the indexed table preserved
the printed row assignments. All eight candidate batches are withheld
from the comparison.

| Recorder pair | Batches in the indexed table | Dates in the indexed table | Required dates |
| --- | ---: | ---: | ---: |
| RO | 4 | 2 | 3 |
| GB | 4 | 2 | 3 |

Python and PowerShell independently counted the same date keys from
the index, which is one publication. The publisher's download
endpoint returned HTTP 202 and zero bytes. The page renderer could
read indexed text but could not display the PDF at its source. No
graph values came from summaries, and no clock fit or relative-error
estimate was run. The 1 ms target remains untested.

The study estimated the nonlinear correction from continuous ambient
cross-correlation and evaluated it with separate pings. Its initial
linear correction relied in part on a matched transient. The frozen
test would compare its nonlinear correction with a freely fitted
constant clock rate on the same pings. It needs a direct view of
Table 3.2 and Figs. 3.7–3.8 to confirm batch assignments and read a
correction interval at each eligible time. If the printed table and
figure do not verify three dates for a pair, that pair needs more
dated calibration batches before it can be compared.

[Check script](check.py) · [Source S5182I](../../SOURCES.md#s5182i-san-ignacio-recorder-clocks) · [Related tag timing check #4613](https://github.com/DenisSergeevitch/whales2human/pull/4613)
