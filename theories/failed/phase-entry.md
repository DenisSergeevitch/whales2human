# T02 · An early return during a predicted pause lost to a shifted cue

@AlexVolkov31 · [#500](https://github.com/DenisSergeevitch/whales2human/pull/500) · 2026-12-21 · Exploratory failed prediction

**Does another voice predict a return before the previous pause length?** A one-second break in a predicted pause appeared on three exposed and two comparison rows. A window five seconds earlier did at least as well by date.

[Original plan](https://github.com/AlexVolkov31/whales2human/blob/c00512c7/experiments/phase-entry-plan.md) · [Replay](../../experiments/phase_entry.py) · [Parent question](../current/shared-rhythm.md)

## A test anchored on B

After a 2–15 s gap between B's last two marked calls, repeating that gap predicts
at least two seconds without a new start. One second after B's latest end,
predict an early return in the following second if another voice A started
during the first second. Contrast that to a landmark without such a start.
This reverses the viewpoint of #493, which counted other starts after a wearer
onset. The common alternative is that a group became active together.

Use one S01 recorder per date. B is the local wearer role and A pools the
other labels. Stay inside one REC for each history and outcome. In May use
Focal and one sheet per history, with the two 20 May tags sharing one date.
Match within tag on prior pause length and B duration, without reusing
landmarks. The previous or next series can enter other histories. Give dates
equal weight and flip the signs of date contrasts together within each date.
The p values describe this selection under date-level sign symmetry.

| A window relative to B's end | Pairs | With A | Peer | Equal-date difference | One-sided p |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 (0, 1] s | 70 | 3 | 2 | +1.250 pp | .500 |
| S01 (3, 4] s | 184 | 2 | 4 | −0.433 pp | 1.000 |
| S01 (−5, −4] s | 162 | 6 | 4 | +1.284 pp | .250 |
| May (0, 1] s | 15 | 0 | 0 | 0 pp | 1.000 |
| May (3, 4] s | 13 | 0 | 2 | −10 pp | 1.000 |
| May (−5, −4] s | 23 | 1 | 2 | −2.778 pp | 1.000 |

The shifts relabel and rematch the windows. The forward shift is a diagnostic
using future information. The 0.034 point lead of the backward shift is too
small to rank the mechanisms reliably. The real cue missed the 10 point
target and lost the planned specificity check. **Retire this warning.**

## Where the difference came from

Development tag results are pairs (with A, peer). 061b gave 40 (2, 2),
078a 1 (0, 0), 085a 8 (1, 0), 090a 2 (0, 0), 106a 7 (0, 0), 114b 4 (0, 0).
The eight later pairs on 091b, 097a, 100b and 115b had no marked returns.
Dropping 061b gave +1.389 points. Ignoring returns within 100 ms of the
forecast changed nothing. In May the 11 pairs on day 140 and four on 143
had no marked returns.

S01 row 1909 ends 88 ms before role 2 starts row 1910. The wearer starts
1911 after 1.738 s. Its peer 1917 has no such marked return. The opposite
happens at 410 vs 497. A starts 411 at +0.630 s without B returning in the
window, while 498 follows 497 by 1.456 s. Rows count the header.

Of 27 May sheets omit 140b/27 and 143a/8 as in #134 and eight further
sheets with nonbinary or missing labels. From 4,239 S01 and retained May
rows, 3,482 are on selected tags. Of 1,343 B rows, 118 have no preceding B,
101 fail the gap, five overlap or restart early, 78 lack edge coverage
and 142 have disputed credits. All 85 exposed landmarks found peers among
814 comparison landmarks. Same-day cross-tag near copies screen credit
retrospectively. A later mark bounds a clip but does not establish complete
coverage, silence or hearing. This is a test of recorded event timing.
A useful follow-up would require independently localized voices with
comparable activity and the same usable landmarks under all shifts.

## Reproduce and check

[S01 · Sharma et al., DSWP and Project CETI](../../SOURCES.md#s01-dominica-dialogues) (dialogues at 7228c8e, link only) · [S04 · Gubnitsky et al.](../../SOURCES.md#s04-may-recordings) (May 2018, original folder terms)

Python 3.12 with xlrd 2.0.2. Use the [27 May files](../../experiments/README.md#other-recordings) and S01 as pinned in [inputs.sha256](../../experiments/inputs.sha256). Run from the root with `D` set to the input directory.

```sh
python3 -I experiments/phase_entry.py "$D/S01/sperm-whale-dialogues.csv" "$D/S04"
```

Each pair line gives tag, exposed and comparison B rows, then both return lags in seconds after the forecast. None indicates no mark in the horizon. The first launch selected the wrong S01 manifest entry and stopped before reading any calls. The corrected loader uses the full dialogue filename.

A separate Decimal calculation read the original CSV and workbooks. It rechecked clip, prior silence, arm, reuse, duration and next-start lag for every printed pair in all three runs. The six totals match. OpenAI Codex designed and ran both calculations for @AlexVolkov31. These encounters have been used before. No fitted parameters, new field observations or independent biological replication.
