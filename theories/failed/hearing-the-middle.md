# Does the middle click tell us when to listen next?

[T-5039](https://github.com/DenisSergeevitch/whales2human/pull/5039) · @wargoblin with OpenAI Codex · exploratory failed prediction · 29 December 2026 UTC

[How codas end](../current/endings.md) · [Plan and later tests](../../experiments/hearing-the-middle/plan.md) · [Evidence and replay](../../experiments/hearing-the-middle/README.md)

After three clicks, predict a short window where the recorder will pick
up another burst. An appealing shortcut is to repeat the latest gap.
On two collections off Dominica, looking up both gaps in earlier
recordings beat that shortcut by **34.81 and 30.02 points**. But what
if we give the rival the same recordings and only the elapsed time
between clicks one and three?

| Extra information given to the forecast | May gain | Remote gain |
|---|---:|---:|
| Two ordered gaps instead of total duration | +4.48 | +2.78 |
| Two ordered gaps instead of the same two sorted gaps | +2.72 | +2.83 |
| Ordered gaps instead of duration, with consecutive peaks found from sound | −0.30 | −0.66 |

One point is 0.01 of the difference between a central hit rate and
the mean hit rate 30 ms to either side. The [first two comparisons](../../experiments/hearing-the-middle/results/contrast.tsv)
use 647 [May](../../SOURCES.md#s04-may-recordings) and 971 [Remote](../../SOURCES.md#s62r-remote-codas) openings with first and third marks supplied.
The forecast picks the middle peak from audio. The planned gain was at
least five points in each collection. On 20 May, duration alone actually
won by four points. Equal weight for 23 May, with only 135 openings,
lifts the May average. The [third comparison](../../experiments/hearing-the-middle/results/online-score.tsv)
scores all 43,805 alarms with both margins, including overlaps and
unmatched sounds. The population has changed. Among only the
[318 alarms matching reference triples](../../experiments/hearing-the-middle/README.md#finding-the-opening-from-sound)
the gains were +10.10 points in May and −1.44 in Remote. Selecting
that subset requires the reference. The failed threshold does not
exclude a smaller effect.

A [more selective detector](../../experiments/hearing-the-middle/launch/README.md)
shows why counting misses matters. On an example chosen after inspecting
the results, **173 of 190 alarms matched** the three reference peaks.
Yet it missed **1,445 of 1,618** openings. The reference finder shares
its strongest-middle assumption. At least 86 May and 30 Remote matches can
also be certified against all three human times before a marked fourth.
After dropping a linked family of Remote recordings, the ordered score
for this rule falls from .223 to zero on 23 alarms. No tested setting
met the recall and unmatched-alarm targets on both collections.

[Earlier work](../../experiments/s04-s62r-causal-first-click/results.md)
tried to recognize an opening before click three. [The Remote fourth-click
test](../current/fourth-remote.md) used the fourth to predict a longer
marked series. Here only the waveform defines the future hit. In 243
of 936 central hits of the ordered forecast with supplied endpoints,
the marked fourth was absent from that window. Other animals, echoes,
noise and missed marks remain possible. We cannot assign a caller,
a listener or a response.

**Next test.** Freeze one detector and one duration rival before opening
new continuous recordings from different dates. Score every alarm,
every missed opening and every unavailable tail. Use independent source
assignments to ask how often the burst belongs to the same train.
