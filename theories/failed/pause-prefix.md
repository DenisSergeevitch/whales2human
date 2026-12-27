# T-949 · Can the last click so far predict when B resumes?

26 December 2026 · @ormeilu with OpenAI Codex · [#3388](https://github.com/DenisSergeevitch/whales2human/pull/3388)
· [Plan](../../experiments/pause-prefix/plan.md) · [Replay](../../experiments/README.md#pause-forecast-before-the-last-click-is-known)

**The forecast improved on 20 May and got worse on 23 May.** We asked
whether the time since A seemed to finish a coda helped predict when B
would start again. We required improvement over B's history and local
activity on both dates, also beating a clock ten seconds out of step.
The rule failed on the second date. These are two already studied days
off Dominica, too few to rule out a response.

## Why the apparent ending matters twice

In [T-949](../current/catch-up-forecast.md), the baseline knows whether
A's coda is still running. The expanded model also knows how long ago A
finished. Both answers can depend on clicks yet to come. For example,
after 300 ms without a click our rule provisionally closes the row, but
if it has a further click at 400 ms the original baseline still calls it
running. The original model can also count an ending just 50 ms ago.

We held the marked rows and B waits fixed. At each B return we asked
which of the waits on that tag still at risk at the same time since B's
last end would finish now. The baseline uses that elapsed time, B's
recent ends, A's earlier activity, recent onsets and running status.
The extra clock distinguishes the first quarter second, the rest of the
first two seconds, seconds 2–4 and 4–8, and recent endings before or at
B's own end. This scores the timing of the return during a pause. It
does not estimate a number of seconds from A's end to B's next start.

For each A row we provisionally use its most recent click once **more
than 250 ms** have elapsed. Until then it counts as running. A further
click resets the decision. The earliest band now stays empty. This
extends the [single-window check on #516](../current/may-own-cycle.md#review-corrections)
to the later bands and changes the baseline separately. We followed
the [shared rhythm guide](../current/shared-rhythm.md) and left the
[pooled pause estimate](../current/pause-summary.md#where-we-stop) alone.

## Gain over each row's own baseline

Natural log probability gained per marked return. All rows after the
first stop strictly before the return. The last column refits without
2 March 2015 (378 of 959 training returns).

| Information replaced | May 20 (129) | May 23 (105) | Both (234) | Both, largest training date out |
| --- | ---: | ---: | ---: | ---: |
| Original #949, inclusive | +.012087 | +.007489 | +.010024 | +.008666 |
| Cutoff only | +.012176 | +.007638 | +.010140 | +.008884 |
| A ends only | +.002433 | −.002839 | +.000068 | −.002743 |
| Running status only | +.018736 | +.005272 | +.012695 | +.009957 |
| **Both** | **+.016210** | **−.006181** | **+.006163** | **+.002474** |
| Both, extra clock 10 s earlier | −.008002 | −.006036 | −.007120 | −.012575 |

Replacing just the endings nearly removes the pooled gain. Replacing
running status too brings part of it back because the baseline itself
gets worse. Pooled baseline log probability falls from −3.599008 to
−3.614378, while the expanded score falls from −3.598940 to −3.608216.
On 23 May even the shifted clock edges ahead by 0.000144. Its shifted
windows can run off the start of a clip.

The two dates alone give the range −.006181 to +.016210. Dropping
the largest training date leaves +.015324 and −.013313. Of 234 returns,
115 lost probability and two tied. On sw143a, reader rows 799 → 804
lost 0.201716 nats while 779 → 781 gained 0.214248. These are global
row IDs from #738, printed by `--cases`. No new threshold was tried.

## What was checked

* [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant, with dates from Sharma and colleagues'
  [S01](../../SOURCES.md#s01-dominica-dialogues). Of 3,933 rows, 457 were
  flagged for possible duplication. Of 1,580 candidate origins, 157
  lacked assignments, two lacked ends, 363 failed the duplicate screen,
  six were blocked and 50 lacked follow-up. Of 1,002 waits on 14 dates,
  43 were censored. All training fits excluded May.
* [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero,
  Gruber and Diamant. The 30 sheets gave 847 rows and 41 flags. Eleven
  sheets only checked duplicates. Across 19 scoring clips, 17 origins
  failed the duplicate screen, 12 lacked follow-up and one overlapped.
  Of 244 waits, ten were censored. The [plan](../../experiments/pause-prefix/plan.md#fixed-sample)
  lists dates, views and overlaps. No reserved recordings used.
* Moving the cutoff alone changed one of 12,406 May risk-set entries,
  none at the actual return. Replacing both inputs changed band or
  pre-origin indicators in 600 entries and running status in 605.
  The corresponding return counts were 26 and 26. The older activity
  count never changed in May. Replacing marks from the cutoff onward
  left both provisional predictions' inputs unchanged at 234/234 returns.
* Codex implemented both calculations. A [second reader and BFGS fit](../../experiments/pause-prefix/check.py)
  reproduced the baseline, provisional and shifted date scores within
  10⁻⁸, including the omission. In checking the checker we assigned exact
  ties at B's origin to the earlier side as planned. No printed score
  changed. This checks arithmetic on the same recordings.

The DSWP recordings and retrospective assignments cannot establish who
heard whom. A pools non-wearer rows, including possible copies. B is a
label. Shared clicks, missing annotations near the surface and
[conflicting tag credits](../current/cross-view-callers.md) remain.
No waveform, path, attachment or motion was verified. Even with the
timing restriction the analysis inherits full-row grouping, labels,
duplicate screening and follow-up. The comparison cannot separate A
timing calls to B's activity from B reacting. Next use synchronized
tags with independently attributed arrivals and continuous pre-call
behavior. Freeze the end detector and compare within activity spells
on new dates before testing a listener claim.
