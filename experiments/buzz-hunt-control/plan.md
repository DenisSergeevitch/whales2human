# Did a buzz pick out a minute or a hunt?

26 December 2026 · @ivan-magda with OpenAI Codex · exploratory audit of [T-2061](../../theories/failed/towards-buzz.md) · [movement guide](../../theories/current/listener-summary.md)

The closest result, [#2061](https://github.com/DenisSergeevitch/whales2human/pull/2061), shares our **10 September 2003 Mediterranean trio and 20 May 2018 Dominica pair** and found three apparent pulls toward a buzzer, which should persist against times in the same two hunts with the same depth order if buzz timing matters beyond which hunts and which direction were sampled.

I saw the published outcomes (+5.97, +7.24 and +7.58 m, three of twelve directions with nominal one-sided p below .05), methods, related [#2082](../../theories/failed/before-buzz.md) withdrawal analysis, file digest and header/sample outside these dates. No new conditional scores. The parent overall test already failed. Its rotations can move a buzz from one hunt to another and change which whale is deeper. A whale rising more than its usual trajectory in a hunt where the other is often above it could look drawn to the buzz. This audit measures how much of those selected contrasts is left within hunts. No reservation, replication or new population test. LOG, SOURCES, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) checked. No outreach.

## Rebuild eight directions

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) only, Tiago A. Marques and the original multi-site teams including DSWP, supplement f35af43, clall.txt SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2. Local analysis only. Each line below is a view in the same exploratory split, full first to last listed click. Hold simultaneous views, other excerpts and annotations including S04 together. No other dates or files. No assumption of continuous coverage.

| Date | Tag | Add to sss (s) | Prior uses |
| --- | --- | ---: | --- |
| 2003-09-10 | sw03_253a | 0 | #1284, #2061 |
| same | sw03_253b | 582.55 | same |
| same | sw03_253c | 2363.91 | same |
| 2018-05-20 | sw18_140a | 0 | #1229, #2061, #2082 |
| same | sw18_140b | 2093.46 | same |

Follow the [parent code](../towards-buzz/towards_buzz.py) at 8f7bf60a, including these conventions.

* Sort (sss, z) per tag and add offsets before differencing. A buzz spans first to last clicks of at least ten consecutive gaps under 0.1 s, joining qualifying runs separated by **at most** 1 s. Split hunts at gaps ≥480 s. Keep first to last click inclusive where duration ≥600 s and median click depth ≥200 m. Interpolate depth linearly if either adjacent click is within 10 s (constant at outer edges), otherwise missing.
* For each tag fit its own change over 60 s by ordinary least squares at 5 s intervals from each hunt start +60 until strictly before end −60, depth ≥200 m at issue, all terms finite. Predictors are intercept, changes over 60 and 20 s just ended, (depth minus tag median of all click depths ≥200 m)/100 and its square, natural log of hunt age in minutes and its square. Keep these in-sample fits fixed. This retrospective audit uses future coverage, interpolation and fitted outcomes. No deployment forecast.
* For sender A and recipient B take g every 5 s from later first click +70 until strictly before earlier last click −130. A at g−5 and B at g must be in retained hunts at ≥200 m and ≥30 m apart vertically. B must be ≥60 s into the hunt and still in it at g+60, with finite residual. Score = (B depth change in next 60 s minus fitted change) times sign of A depth at g−5 minus B depth at g. Positive is toward A's side even if B overshoots. Retain each A buzz ending 5 to strictly under 10 s before an eligible g. Keep repeated windows. Require more than 96 eligible ticks and a case per direction. Verify parent counts 63,32,51,27,40,41 and 93,93 in sender then recipient order. Stop and reconcile any discrepancy.

## Change the comparison, keep the cases

For every buzz subtract four references from the same score. Average by buzz within direction. Report all eight, decide separately on the three selected (253b→a, 253c→a, 140b→a). No averaging over these post-selected directions to claim significance.

1. Parent expectation, now exact. Mean over circular shifts of the buzz index among N eligible ticks, integers 24 through N−25 inclusive, [as coded](../towards-buzz/towards_buzz.py). Compare against the published Monte Carlo values.
2. All eligible ticks of the same ordered pair in **both same hunts**, using A at g−5 and B at g.
3. Primary reference. As 2, also same sign of depth difference. This is the exact expectation when rotating buzz positions by every offset including zero within that cell. Retain singleton cells at zero contrast and count them. The change from 1 to 2 measures hunt composition plus dropping the shift exclusion, from 2 to 3 depth order. Also give the all-tick reference without the shift exclusion to isolate it.
4. As 3, also same five-minute block of B's hunt (floor of age in seconds / 300, five response lengths). This challenges residual confounding by dive phase, at risk of comparing overlapping minutes. Report cases with no alternative tick at least 60 s away for 3 and 4.

**Decision.** Test whether a majority of each direction's exact parent excess remains after conditioning. Require a positive parent excess, strictly more than half retained at 3, and a positive 3 after omitting each B hunt in turn (drop its cases, fixed fits). A nonpositive parent or ≤half retained or any nonpositive deletion defeats that robustness claim. Fewer than two B hunts with cases leaves deletion unresolved. Report full deletion ranges, including loss of the largest hunt, and an example with negative contrast when available. The fraction describes attribution of an existing contrast, not a biological threshold. No pooling of distinct dates as independent trials within a direction.

**Challenges, descriptive only.** Repeat 3 adding −20 and +20 s to A alone before reconstruction (parent clock stress scale, not a bound). To check movement already underway, repeat 3 using the same direction sign at g but B's residual for g−120 to g−60, requiring g−120 in the same hunt, age there ≥60 s and finite residual. Restrict both post and earlier references and cases to that common coverage. Count earlier windows ending after actual buzz onset. This retrospective control can itself be biased by conditioning on later depth order. No absence inference, power claim or listener check from two selected dates.

Separate tags and sustained deep records support tracking depth but cannot prove who clicked or continuous attachment. The [Mediterranean alignment](../../theories/failed/sonar-on.md#the-new-clock-for-10-september-2003) rests on short shared sequences. No independent arrival, propagation, clock drift, echo, detector delay or sample precision bounds. Do not infer response order or hearing. Next test needs fresh synchronized pressure and sound, assigned direct arrivals and movement before arrival.

Run `python3 -I experiments/buzz-hunt-control/score.py "$D/clall.txt"` for counts, contrasts and checks. Rebuild the decisive counts and within-cell contrasts separately from source. Publish aggregates only.

## 26 December, after primary scores, before the additional control

All three selected directions retained a majority at step 3. All three shrank at step 4. This motivates one more **post hoc** specificity check. [T-2066](../../theories/failed/buzz-after-buzz.md) reports nearly simultaneous starts on two of these tags. B's own pursuit or a shared mark could explain a change in B's trajectory. Split every step 4 cell again by whether **any B buzz starts** in [g−60,g), using the same run definition, even if the buzz continues past g. Keep all cases. Report how many have such a start and the mean contrast among the others, centering both cases and controls within the split cells. A zero flag means no listed start. It cannot certify silence. This retrospective annotation can include information beyond issue.

Show how variable the overall contrast would be if the buzz indices moved within those final cells. In chronological order of first eligible tick, for each cell containing a case, draw 9,999 independent uniform integer offsets from zero to cell length minus one (NumPy default_rng(3156), reset per direction). Move all cases in the cell by the same offset circularly in eligible-tick order and average centered scores across cases per draw. Print the central 95% range (linear quantiles) and count at or above observed allowing 1e−9 m rounding. This checks timing against a local reference. Compression, boundaries and movement trends limit exchangeability, and the three leads were selected. No significance verdict, independent confirmation or change to the original criterion.
