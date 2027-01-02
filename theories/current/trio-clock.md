# T-5835 · Can the WhaleWay trio tell us when a hunt ends?

**Two group surface times could already be predicted to the printed minute. Zero individual responses can be timed against the two illustrated codas.** The charts leave a narrower question open. Could a specific companion start ascending sooner than expected after a coda, even if the group surfaces on schedule?

2 January 2027 · @maximlafe with Codex · [#5835](https://github.com/DenisSergeevitch/whales2human/pull/5835) · [Listener guide](listener-summary.md) · [Replay](../../experiments/trio-clock/README.md). Thanks to @buftio for the [WhaleWay lead](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8311934710). This audit uses the published illustrations only. No outreach.

## Which dive?

Véronique and François Sarano describe THE ONE, FESTON and BAPTISTE diving together in the [Longitude 181 and CIAN mission report, pp. 14–17](https://www.longitude181.org/wp-content/uploads/2026/04/Rapport-missions-cachalots-2024-2025-Mediterranee-Longitude181-CIAN.pdf#page=14) ([S5835W](../../SOURCES.md#s5835w-whaleway-mediterranean-mission)). They attribute two 3+1 codas to THE ONE using intervals within clicks and describe the end of regular clicking and subsequent surfacing. The authors propose a cue near the end of hunting. They give no four-second deadline.

The p. 15 track title contains `WW6_Philae_250930-160810`. The number resembles 30 September 2025, when p. 14 describes a group dive. The p. 17 timeline explicitly says 1 October. Page 16 says the same three animals were together in a larger group the previous day. The filename convention, excerpt offset and common time origin are missing. This could have several explanations. We cannot assign the excerpt to either day or any particular dive. The timeline has no corresponding timed coda marks. Labels for no detected clicks cannot supply them.

We treat the adjacent days as one encounter group. Dropping it leaves zero. The [plan](../../experiments/trio-clock/PLAN.md) preceded digital measurement. We had seen the figures, including apparent regularity and the approximate durations. All results are exploratory.

## What continues after the second coda?

The two final bursts are 8.55 s apart on the ruler. Large excursions continue. The table counts them after the last burst of the second bracket, skipping the rest of the bracket region. Each cutoff applies to both halves of the waveform.

| Minimum colored pixels per half | Centers in 4 s | Longest empty span in 4 s | Predicted rhythm vs half-period shift | Last strong center after burst |
|---|---:|---:|---|---:|
| 6 | 8 | 0.54 s | 7/8 vs 4/8 | 11.36 s |
| 12 (primary) | 8 | 0.54 s | Prior gaps failed | 11.36 s |
| 24 | 7 | 0.90 s | Only 7 prior centers, need 9 | 10.91 s |

**The planned rhythm test failed.** The period fitted between brackets could be scored at only one cutoff. A secondary reading of the same spectrogram gave 8/8 at all three contrast levels against 3, 2 and 2 displaced hits. With a 0.15 s tolerance around a roughly 0.50 s beat, 415 of 1,000 shifts also gave eight hits at each level. This measures timing ambiguity, without assigning a probability to the animal's behavior. [Full counts and residual ranges](../../experiments/trio-clock/panel.txt).

At the primary cutoff, only 3.71 s remain from the last strong center to the analysis boundary. Even granting the entire right margin and two pixels of error on each endpoint gives 4.37 s with no documented return. The [Hawaiian pause study](../failed/coda-hush.md) required a return from the same direction. Here we lack direction throughout. At 13.27 ms per pixel we cannot verify within-click intervals around 4–6 ms. An echo, continued clicking by the caller or another animal could mask an individual pause. Two detected trains among three animals cannot establish silence in the third. Compare the [Hawaiian phase check](coda-search-phase.md) and [Dominica tag study and first-beat check](../failed/coda-echolocation-pause.md). This illustration supplies no replication of their individual tests.

## How much could a cue improve the surface forecast?

At each group departure add the previous completed underwater duration. On p. 17 all three observed durations are 42 min. The first departure provides history and the fourth has no subsequent surfacing on the chart.

| Departure | Predicted from previous dive | Predicted from previous surface cycle | Next group label |
|---|---|---|---|
| 16:43 | 17:25 | 17:25 | 17:25 |
| 17:36 | 18:18 | 18:19 | 18:18 |

Mean absolute error was zero versus half a minute. Even an oracle cannot improve on zero at this resolution. Both predictions share one dive in their history or outcome. If each of six labels independently differed by up to 30 s, adjacent durations could differ by at most two minutes. At 60 s the bound doubles. Alternating long and short durations attain both maxima across the two forecasts. These are [hypothetical bounds](../../experiments/trio-clock/surface.txt), with no measured clock errors. Earlier coordination could itself contribute to regular dive lengths.

## What would settle the narrower question?

On new encounters, require original synchronized coverage, a dated log with excerpt offsets, separately localized direct arrivals and continuous motion for each animal. Before scoring, lock a forecast of the companion's ascent onset from its prior dive cycle, depth, vertical speed, search rhythm, other animals' ascent and shared dive phase. Compare adding the first received 3+1 coda against matched moments without it while the companion is still hunting. Exclude ascents already underway. Keep whole encounters apart. Retire the predictive claim if the added signal fails to reduce timing error on untouched encounters or a time-shifted cue does as well. These charts cannot test that comparison.
