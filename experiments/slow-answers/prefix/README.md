# Did the second series start after the first was recognisable?

**Only four of 16 close starts on distinct dates passed both timing checks.**
The second direction had already started in eight. In five it began later,
but one of those five did not yield a recognisable second series on replay.
Three remain unresolved. None of the five had enough earlier clicks to test
whether the second series was already running.

This qualifies a possible interpretation of [T-2619](../../../theories/current/slow-click-answers.md).
The original one-minute comparison and its undecided verdict stand. A
whale might respond to one click. Here the cue is a pattern of at least
five. Predictions concern arrivals at the recorder.

@ormeilu with OpenAI Codex · 27 December 2026 · [#3708](https://github.com/DenisSergeevitch/whales2human/pull/3708) · [plan](plan.md) in
`fc9e9c6b63`, [boundary rules](plan.md#implementation-details-fixed-before-scoring-27-december)
in `71234583e3`. Both commits preceded scoring locally. The first score
and independent SQL recount preceded publication of the branch and draft.
Exploratory. Same encounters as T-2619. See the
[slow-click guide](../../../theories/current/slow-click-summary.md).
[#3338](https://github.com/DenisSergeevitch/whales2human/pull/3338)
studies copies on different tags elsewhere.

## What was available when B began?

T-2619 compares the first listed clicks. We follow the direction of
the first click of A until the gaps establish a slow series and we can
check that its last click was isolated. Call that time D. We keep the
same deadline, one minute from A's first click. We repeat the check for
B by file end. This is a replay on selected cases with known anchors.
It cannot estimate the chance of a new caller in an arbitrary minute.

| [Count](output.txt) | All files | Earliest file per UTC date |
| --- | ---: | ---: |
| T-2619 cases | 56 | 47 |
| Any pair within a minute | 18 | 16 |
| First two directions within a minute | 18 | 16 |
| B by D | 10 | 8 |
| No qualifying A by deadline | 2 | 2 |
| B anchor missing | 1 | 1 |
| B more than half a second after D | 5 | 5 |
| Of those, B also passes | 4 | 4 |

There were no starts in the half-second guard. Removing each of 33
weeks in turn leaves 14–16 close starts, 7–8 already begun and 3–4
passing both checks. No independent validation set. The earlier 15.4
expected hits refer to the original 56 files and their original window.
Comparing four with that number would give the wrong denominator and
more time to the control.

Even allowing four gaps of just 3.5 s, three of the 16 date-first
starts came too early. In the [second implementation](recount.txt),
among the 13 with order resolved, B began by A's fifth group in five,
by the last group of the qualifying prefix in seven and by D in eight.
For example, on 13 May 2022 B started at 105.83 s, A's fifth group at
125.69 s. On 6 July 2023 B began at 74.75 s after the last group
(72.36 s) but just before the isolation check finished (75 s).
Neither case establishes when any animal heard a sound.

## Can B's previous beat explain the later starts?

Before looking up B we projected the last three steady marks in
each direction, first before A, then before D for later starts.
The control shifts the projected beat half a cycle within the very
same history. Among 15 date-first hits with anchors, one had a usable
prior triple and missed both phases (25 July 2024). Across all files
two of 17 had triples and both missed the two phases. **Zero beat hits and zero opposite-phase
hits give no informative signs.** The five later cases had no qualifying
triple at either cutoff. A starts only 14.11 s into one of those files.
A short record or a missed click can erase the history. No test of a
listener effect or its absence is supported.

Only one of 112 first rows (two per recording) supplied the planned
long steady masking control. On 26 August 2024 an intact row began
at 45.89 s. Removing the fourth group left that start unchanged.
Removing groups four to six opened a 24.73 s gap and moved the detected
start to 83.05 s, on the beat projected from the first three groups.
This row was A in a file without a close pair. The failure is possible,
but this one example cannot estimate its prevalence in B.

## Checks added after scoring

* **One missing first mark.** Of 14 close pairs with both prefixes
  reconstructed, four were later. Deleting the first B group and
  retaining its direction left four later, but two were new (6 July
  2023 and 12 August 2024). Five still started early, four rows were
  lost and one slipped past the deadline. The halfway deletion removes
  nothing and reproduces the intact count. None of the 15 resolved B
  starts followed an A prefix group by 0–0.5 s. These deliberate losses
  test the readout, without demonstrating physical masking by A.
* **Which pair survived the jitter screen?** [after.py](../after.py)
  counts six close files among 32 with at least two rows that usually
  break when jittered. Only **five of 32** have the *same* two rows
  meeting both conditions. On [9 June 2022](../../slow-listeners/2022-bouts.csv)
  A and B started at 61.02 and 100.67 s. B and C passed the screen,
  C at 300.51 s ([jitter shares](../heard.csv) .42, .10, .07).
  This distinction affects the diagnostic only. Of the five later cases
  only 12 August 2022 passed that screen on both sides. Its B row failed
  the fixed-direction replay. The parent's fainter-click search also
  places B at 201.65 instead of 228.55 s, before D at 208 s. That search
  uses the eventual pace. It cannot serve as a prospective forecast.

The array gives bearings, with possible echoes, vessel noise and moving
or coincident sources. The archive's echo flag cannot prove a direct
path. The same animal may return across dates. We have no measured
arrival at B, no independent movement and no estimate of what the
detector missed. A decisive test needs continuous recordings at two
independently tracked males, B's rhythm and movement before A, and
matched opportunities with and without A in the same conditions.
Keep the first eligible series per encounter and compare B's next
start with its prior pace alone and with the additional received cue.

## Replay

Python 3.12.13 with DuckDB 1.4.3. From repository root with an external
directory in `$D`, download only the three required deployment tables
(98 MB total). No manual labels. Run in order. The first script checks
[SHA-256](inputs.sha256) for all 14 files. The second starts from
[cases.csv](../cases.csv) and independently groups the marks in SQL. It also checks the prior
rhythm by searching only directions compatible with B at scoring time.
This reproduces 15 unknown histories and two misses before A and five
unknown histories at D.

```sh
for y in 2022 2023 2024; do
  curl -fL "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/$y.parquet" -o "$D/$y.parquet"
done
python3 -I experiments/slow-answers/prefix/audit.py "$D"
python3 -I experiments/slow-answers/prefix/recount.py "$D"
```

[Audit](audit.py) · [all cases, masks and weeks](output.txt) ·
[recount](recount.py) · [diagnostics](recount.txt). In the case list
`outside` means no close first pair and `-` means no applicable test.
Mask entries are intact / one deletion / three deletions.

University of New Hampshire and JASCO Applied Sciences, *AEON Raw Passive
Acoustic Data* (2025), NOAA NCEI, [S-AEONL](../../../SOURCES.md#s-aeonl-aeon-slow-clicks)
and [S-AEON](../../../SOURCES.md#s-aeon-aeon-recordings). Reused the
T-2038 tables by @abarsegov, T-2619 by @NikitaZhidkov and the
[T-2986 release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
by @lemonleks. No raw audio, Parquet files or individual click tables redistributed.
