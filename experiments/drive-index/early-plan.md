# Were the two earlier starts audible at the buoys?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Addendum to the [main plan](plan.md), after reading the source logs.
The first file runs from 21:35:43 to 22:03:20 UTC on 27 November 2023.
Both earlier times are inside it. The log questions whether the
speaker was connected or in the water. The two well-detected starts
in [T-3142](../key-search/README.md) are known. Extraction of the
main cuts has begun. I have checked headers, clocks and agreement
between exports. I have not inspected these earlier pressure cuts
or scored the new close inputs. Keep all original tests unchanged.

Use **all six** logged start times, 21:40:56, 21:41:17, 21:44:25,
21:49:28, 21:52:35 and 21:55:17. Label these rows E0, E1, 78, 79,
80, 81. E0 and E1 are local names. These starts have no corresponding
released speaker track entries. In particular we will not borrow the
position stored under the waveform's later key. All times lie well
inside the same recording. Use all four Tetra-Top channels and the
four drive voltages under 78–81. Use complete cuts, window starts,
filter and signed scores at absolute maxima as in the main plan.

1. Without a range prediction, search 0…65000 samples independently
   on each buoy in both windows. A drive match needs both absolute
   correlations ≥0.15 and the two lags within 100 samples (1 ms).
   Require at least three buoys for a hit. Show all 24 cells and
   whether each hit still has at least two useful shared close
   inputs under the main rule, omitting the geometry gate. Use the
   main input lag search −1000…65000 to allow for a nearby buoy.
   Keep the voltage test primary even if the input test fails.
2. Repeat the voltage test with remote cuts starting **two seconds
   earlier and later**. The pressure intervals then cannot overlap
   the primary cut even with the full lag search. A +137 ms shift
   within a 650 ms search would reuse eligible peaks. Count duplicates
   and compare every ordered pair of distinct November drive traces
   against each other on the same two-window grid, including a search
   from −1000 to +65000 to expose near-zero duplicates. Treat a
   two-window match there as evidence against key specificity.
3. Coverage requires all cuts, both known alignments 80→78 and
   81→79 as the only hits on the four released starts, no two-window
   drive duplicate and no hit on the displaced cuts. With working
   controls predict zero hits at E0 and E1. Any hit there would
   challenge this prediction. Show weak single-buoy matches and
   all four omissions, retaining the three-buoy threshold. No
   correction to the primary test based on the result.

These measurements cover time near two starts, a band and a lag
interval. A shifted clock, position beyond range, poor coupling,
weak or masked arrivals and vessel activity can prevent a match.
Signals from a device on the boat need not reach the underwater
recorders. No match cannot prove a dry run, silence or disconnection.
A match can arise from retransmission, coupling or a shared signal.
It cannot identify a unique physical path. The notebook reconstruction
does not recover two missing raw signal records.
