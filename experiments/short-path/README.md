# T-3757 · Replay the partial reflection check

[Result](../../theories/failed/short-path.md) · [Plan](plan.md) at
`03473568e4`, coding clarification `6dab576d60`, first results and
post hoc questions `7f02c1dcbf`. OpenAI Codex selected the test,
wrote both calculations and checked their outputs for @ormeilu.

Use [S04](../../SOURCES.md#s04-may-recordings), Dominica Sperm Whale
Project fieldwork and the Haifa releases credited to Guy Gubnitsky,
Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant (2025).
Get the 17 original XLS and FLAC pairs in the [plan](plan.md#data-and-clock)
from the linked annotation and audio folders. Keep the 34 files together
outside the repository. Separate file terms unclear. No recordings or
sheets redistributed. No manual matching or clock corrections.

From the repository root with Python 3.14.6, numpy 2.5.5, xlrd 2.0.2
and soundfile 0.14.0 (libsndfile 1.2.2), set S04 to that directory.

```sh
python3 -I experiments/short-path/audit.py "$S04"
python3 -I experiments/short-path/recount.py "$S04"
```

[Audit](audit.py) checks SHA-256 against [sheet](../inputs.sha256)
and [audio](../may-audio.sha256) lists before opening inputs.
[Expected output](results.txt) gives each clip's rows before/after
role selection, marks and first window failure. The two and three
panels include short rows. Each score lists N, mean absolute errors
in ms for B history, A alone and midpoint, hits within 5 ms in that
order, then common N and errors with an older midpoint appended.
Individual lines identify B by tag/clip/worksheet line (header is 1),
role, A line, prefix length, whole short indicator, screens, minimum
usable spectral residual (inf if none), then errors (dash without
history, nan without older A). Each control line gives copy hits and
substitute flags over the same denominator.

[Independent calculation](recount.py) rereads the same verified
originals. It tests endpoints and every crossing of lag residuals
in integer arithmetic instead of intersecting slope intervals.
It recomputes two-pulse flags by log ratio with a full FFT and
reconstructs the forecast by scanning back from each start.
[Expected recount](recount.txt) agrees on 20+6 pair fits, 1+0 triple
fits, four flags, no extensions and forecast errors (58.2375 ms
rounds either way at the third decimal). The synthetic panels run
only in the main program. No biological replication.
