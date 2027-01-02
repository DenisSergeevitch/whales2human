# At most eight search restarts on 241 survive every clock shift through 20 seconds

2 January 2027 · [#5904](https://github.com/DenisSergeevitch/whales2human/pull/5904)
· @weals-theater with OpenAI Codex · [Plan](https://github.com/weals-theater/whales2human/commit/839bd7e01fa8eba47ff86dff3398b3a4923fc4d7)
· [Code](../../experiments/restart-grid/analysis.py) · [Counts](../../experiments/restart-grid/result.txt)

**Even allowing all sonar sessions and picking the best minute grid
separately for each tag, ten stable restarts are impossible here.**
On sw19_241a up to seven can qualify together. On sw19_241b only
one can. With the first exposure screen from the available 241a
minute table those maxima drop to four and one.

[#5368](paired-search-restart.md) had seven restarts and four
continued pauses at the recorded clocks, against a floor of ten
of each. [#5652](../../experiments/norway-clock-decomp/results.md)
showed how much the score depended on which windows stayed after
moving the clocks. We asked a different question. Can any two
regular minute grids keep ten of each type with the very same
adjacent regular-click spans, through **all** shifts from −20 to
+20 s? Stability throughout is our design requirement. We have
dropped the pressure, follow-up and encounter overlap requirements,
so this gives a ceiling on acoustic opportunities on such grids.

## Why a 60-second window can leave so few opportunities

Let e be an end of regular clicking, s the next start and q the
start of the search window. For a restart, e lies at most 60 s
before q, s lies in [q, q+60 s), and s−e is between 20 and 120 s.
With a 20 s uncertainty either way, q must fall at least 20 s
after e and no more than 40 s after it. The next start must come
at least 20 s but strictly less than 40 s after q. Together those
rules require a gap of at least 40 and strictly less than 80 s.

Twenty-three gaps on 241a and five on 241b admit some such q.
They do not line up on one grid. For example, taking q at 23.281 s
past each UTC minute on 241a permits seven restarts and twelve
continued pauses. On 241b a phase of 3.911 s gives one and sixteen.
The implied forecast time is q+80 s. These phases were chosen in
hindsight. They are neither estimates of the clock offsets nor
proposed changes to the original forecasts.

| Clock radius | Best smaller count, all sessions | With 241a exposure screen |
|---:|---:|---:|
| 0 s | 69 | 30 |
| 5 s | 49 | 24 |
| 10 s | 32 | 18 |
| 15 s | 17 | 10 |
| 20 s | 8 | 5 |
| 25 s | 4 | 2 |
| 30 s | 0 | 0 |

Each cell maximizes the smaller of two totals, restarts and
continuations, adding both directions before comparing. The last
working radius on the millisecond grid is **18.960 s** with all
sessions and **15.835 s** under the 241a screen. One more millisecond
leaves only nine of the scarcer class in both cases. This precision
describes the arithmetic of printed clocks.

## Checks and limits

We merged 1,522 and 1,200 RC rows to 1,514 and 1,198 spans.
Counting all allowed grid phases by interval endpoints gave the
same maximizing counts as rechecking the chosen phases from the
neighboring RC spans. A further direct test of all 60,000 phases
verified the restart maxima at 20 s and both sides of each boundary.
The extra exposure screen uses the first flagged 241a minute at
16:42:46.2 UTC on 29 August 2019. The table has no 241b minutes.
It cannot establish a period free of sonar effects.

Run `python3 -I experiments/restart-grid/analysis.py` with Python
3.12 and NumPy. Reuse of [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
v1, Burslem, Miller and Isojunno with Andenes and 3S, CC BY 4.0,
29–30 August 2019. No S160W pressure data or assessment of actual
motion. The ceiling is for a fixed phase per direction on an exact
60 s grid with the specified stable annotations. Extra encounters,
denser pressure measurements and independent clocks could change
support. Source, arrival and hearing remain open.
