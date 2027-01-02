# Even the least favourable sets of seven disjoint Gulf control windows leave a positive contrast

T-5986 · [#5986](https://github.com/DenisSergeevitch/whales2human/pull/5986) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/11aa0c0881899866ba447e94b199f3bd0447e481/experiments/gulf-control-spacing/plan.md) · [Analysis](../../experiments/gulf-control-spacing/analysis.py) · [Output](../../experiments/gulf-control-spacing/result.txt) · Related [#4386](https://github.com/DenisSergeevitch/whales2human/pull/4386), [#5908](https://github.com/DenisSergeevitch/whales2human/pull/5908), [#5746](https://github.com/DenisSergeevitch/whales2human/pull/5746)

The [Gulf result](../../discoveries/down-after-a-call.md) compares 12-minute outcomes at control moments only three minutes apart. A stretch of unusual echoes can therefore enter several controls. **Even choosing the controls separately in each encounter to reduce the contrast cannot erase it** when every set has maximum size.

Each window scores sinking minus rising fits divided by all fits plus three. It covers piece centres more than six and at most eighteen minutes after the anchor. A 720-second gap separates those centres between windows. Requiring 780 seconds also allows for the minute of sound behind each piece. The control times lie on a three-minute grid, so the latter threshold effectively requires 900 seconds.

| Panel | All 26 | Seven controls, 720 s | Six controls, 780 s |
| --- | ---: | ---: | ---: |
| 73 selected encounters | +0.11542 | +0.07199 to +0.15092 | +0.06542 to +0.15424 |
| 87 earlier encounters | +0.12672 | +0.08242 to +0.15842 | +0.07511 to +0.16414 |

There are 100 largest choices per encounter at 720 s and 80 at 780 s. The program either skips a control or adds it to the best earlier compatible prefix. Among equal counts it keeps both extreme score sums. Because encounters enter equally and the choice in one does not constrain another, the average of their minima is achievable.

In the 73-encounter panel at 720 s, 34 contrasts stay strictly positive, 17 stay strictly negative and 15 can take either sign. Others include a zero boundary. Encounter 21 reaches −0.47908. Forcing all encounters onto the same three-minute grid phase out of four gives +0.11191 to +0.12309. Time separation removes a particular kind of repeated measurement, without creating independent biological samples. No listener or individual dive is assigned.

## Replay and scope

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI via NOAA NCEI) via @Tenischev’s #4386 encounter and moment tables. Optimize control selection subject to distinct outcome windows. All observations were used before. Code checks derived input bytes against the [plan](../../experiments/gulf-control-spacing/plan.md) and runs without external packages or manual steps. From the repository root use Python 3.11 or later.

```sh
python3 -I experiments/gulf-control-spacing/analysis.py
```

Compare with [the complete output](../../experiments/gulf-control-spacing/result.txt). Enumeration and interval scheduling agreed for each encounter. The lowest date-deletion bound across panels and both spacing rules was +0.05549. This bounds selection among comparison windows. Shared conditions, path substitutions and uncertainty over who moved remain.

**Next test.** Preselect nonoverlapping control periods on fresh recordings with synchronized positions and independent depth measurements.
