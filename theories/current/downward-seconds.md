# About 51 extra seconds of downward fits, 21 with upward fits too

T-5916 · 2 January 2027 · @weals-theater with OpenAI Codex · Exploratory

In 59 Gulf encounters after a selected coda, downward echo segments
cover **50.8 seconds more** of minutes 6–18 than at comparison times
with at least as much prior rise and as few recent segments. The
grouped interval runs from **14.2 to 88.9 seconds**. A full extra
minute remains unresolved. Upward coverage also rises by 28.9 seconds.
For 21.4 seconds of the difference there are fits in both directions.

These are differences in **marked time** on the same hydrophone.
Two downward fits covering the same second count once. No source
is followed from one fit to the next. The result does not mean that
one animal spent 51 more seconds diving.

## How the comparison changes

Mean selected minus control coverage in seconds. Require a complete
60-second segment within the 720-second window. A slope ≥.3 ms/s is
downward and ≤−.3 upward. The second and third rows keep exactly the
same encounters and differ only in the comparison clocks.

| Panel and controls | N | Down (95% interval) | Up | Both | Down without up |
| --- | ---: | ---: | ---: | ---: | ---: |
| New, all | 73 | +51.2 (15.7 to 87.8) | −34.1 | +3.8 | +47.4 |
| New, all on supported sample | 59 | +32.8 (−2.3 to 68.8) | −13.3 | +7.9 | +24.9 |
| New, strict | 59 | +50.8 (14.2 to 88.9) | +28.9 | +21.4 | +29.4 |
| Known, all | 87 | +39.9 (7.7 to 72.8) | −40.9 | −7.0 | +46.9 |
| Known, all on supported sample | 61 | +13.6 (−18.7 to 47.1) | +0.4 | +2.4 | +11.2 |
| Known, strict | 61 | +24.5 (−12.7 to 62.2) | +28.8 | +12.3 | +12.2 |

In the primary strict comparison, **down without up** spans −5.4
to +65.0 seconds. Thus a positive estimate for all downward coverage
need not hold clearly for time with only one sign. The earlier panel
also leaves zero possible for the main contrast. All dates are reused.

The [parent net](../../discoveries/down-after-a-call.md) is a signed
ratio of counts. Here downward and upward seconds can increase
together because several echoes can be marked in the same minute.
The [strict comparison](../../experiments/group-turns/phase_turn.txt)
can favor particularly quiet controls. Its prior windows use centers,
so pieces can reach up to half a minute beyond the clock. Ending
history centers 30 seconds earlier gives +55.5 seconds on 60
encounters. Clipping edge pieces instead gives +50.4 on the original
59. Omitting deployments in turn leaves +42.5 to +63.4 seconds.

## Checks and limits

The [plan](../../experiments/downward-seconds/plan.md) specifies
coverage, 50,000 draws of connected date groups and the minute
threshold. The 59 encounters share 51 such groups. Codex verified
the published direction counts at all 4,320 clocks and independently
counted second-by-second coverage. Seconds with no fit are unmarked,
with unknown movement. Detection, echo ambiguity and dive phase can
all matter. Independent depth and sound tracks would help distinguish
the caller from possible listeners. No original claim changes.

[Program](../../experiments/downward-seconds/analysis.py) ·
[Results](../../experiments/downward-seconds/result.txt) ·
[Two paths](../../experiments/dual-echo-dive/results.md) ·
[Equal counts](../../experiments/echo-opportunities/README.md).
Data from [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
by BOEM, Cornell and WHOI via NOAA NCEI, via @Tenischev's derived tables.
