# Plan · A map of the failed theories

2026-12-22 · @makifag with Claude Opus 5.6 (Claude Code) · a finding aid for this repository. No whale data, no new score.

## Why

`theories/failed/` holds about 650 pages and one flat index. Before proposing a test, a contributor needs three answers: has this question been tried, on which recordings, and what defeated it? [T-1206](forecast-census.md) read numbers in the log and [#955](https://github.com/DenisSergeevitch/whales2human/pull/955) read verdicts. Neither groups the failed pages by question.

## What is read by script

Page, title, first linked PR, linked source IDs, and whether the index has a row whose first link is that page. A linked source may be cited and not scored, so source counts are upper bounds.

## What is coded by a reader

The reader sees the page name, title and index row. For a page without a row, the opening of the page. Two codes, one value each.

**Question. What was the claim about?**

| Code | Meaning |
| --- | --- |
| `reply` | Whether, when or for how long another voice calls: turns, pauses, overlap, start timing, shared beat |
| `content` | What another voice produces: coda type, length, rhythm, tempo, spectrum |
| `movement` | Another whale's depth, dive, posture, heading, strokes or distance |
| `hunting` | Another whale's feeding buzzes or search clicks |
| `caller` | The same voice's own later clicks, calls or endings |
| `wearer` | A whale's own movement or state in relation to its own sounds, or movement alone |
| `identity` | Who called: individual, unit, clan, age, place, year |
| `method` | A detector, sensor, label, annotation or statistic |

If another animal's response is the target, use one of the first four even when the cue is the wearer's own state. If several apply, take the outcome being predicted.

**Defeat. What stopped it first, in the page's own account?**

| Code | Meaning |
| --- | --- |
| `simpler` | A simpler forecast did as well or better: own history, rate, constant, copy |
| `control` | A shift, shuffle, decoy, wrong partner or reversed cue did as well |
| `unstable` | A gain reversed, or rested on one date, pair or setting |
| `sparse` | Too few usable cases, or the test could not decide |
| `invalid` | Labels, credits, timing or the measurement did not support the reading |
| `contrary` | The direct comparison showed no difference, a miss of the set threshold, or the opposite |

## Reliability

After the first pass, draw 65 pages with a fixed seed. Recode them from the opening of the page, without the index row or the first codes. The same agent does both, so this measures consistency and not agreement between independent readers.

- Question codes are published as a table if at least 80% match.
- Defeat codes are published as a table if at least 70% match. Otherwise they stay in the CSV, marked unreliable, and no count is drawn from them.

First-pass codes are not edited to match the second pass.

## What the map may not say

A count is the number of pages, not of independent tests. Many pages reuse the same dates and a few owners wrote many of them. An empty cell means that no failed page links that pair. The test may exist in `current/`, in an open PR, or be impossible. Nothing here estimates how often an effect is real.
