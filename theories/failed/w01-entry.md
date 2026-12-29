# W01 · Waiting for a slowdown missed five starts that counting caught

**The ninth click caught 13 of 20 next starts. Even choosing the best
click afterwards could catch only those same 13.** Waiting for the first
long gap caught eight. Four times the other voice had already started
and once there was no warning. Retire this two-second forecast on these
annotations. This comparison had no room to show a gain over nine.

@ormeilu with OpenAI Codex · [#4347](https://github.com/DenisSergeevitch/whales2human/pull/4347)
· 28 December 2026 · [plan](../../experiments/w01-entry/plan.md)
· [ending guide](../current/ending-guide.md) · exploratory, all dates reused.

## One target from the start

A coda is a short series of clicks. [W01](../../discoveries/closing.md)
uses a gap of at least 100 ms in a fast coda to predict that at most
two clicks remain. [T-463](w01-listener-start.md) scored 267 waits
to 38 starts. A later decision can point at a different start.
Here every rule gets one chance at the same next start, even if it
comes before the slowdown. Unlike [#223](advance-warning.md), the target
is another voice. Unlike [T-240](final-slowdown.md), the decision needs
no knowledge that a click was last.

At click nine of A we choose the most recent other role B in that
conversation. We need two earlier B starts and no B clicks from A's
onset up to but excluding nine. We keep the first qualifying A per
interval between B starts. The first marked B start from nine through
ten seconds later is the target. A warning must come strictly before
that start and at most two seconds earlier. The decision can use only
an A click from nine on. All rules face the same recorded activity
and the same B history. An abstention costs a miss.

| Date | Targets | First long gap | Nine | Fitted count | B repeats its interval | Any click in hindsight |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 | 2 | 0 | 2 | 2 | 2 | 2 |
| 24 and 29 Apr 2014 | 0 | — | — | — | — | — |
| 2 Mar 2015 | 11 | 4 | 5 | 5 | 3 | 5 |
| 19 Mar 2015 | 1 | 1 | 1 | 1 | 1 | 1 |
| 26 Mar 2015 | 3 | 2 | 3 | 3 | 3 | 3 |
| 31 Mar 2015 | 3 | 1 | 2 | 2 | 1 | 2 |
| Total | 20 | 8 | 13 | 13 | 10 | 13 |
| Mean of five date fractions | | 47.27% | 82.42% | 82.42% | 72.12% | 82.42% |

The best fixed count on the other dates was always nine, breaking
ties toward the first click. B's own clock warns on the first permitted
click from two seconds before its extrapolated start. The hindsight
column checks every permitted click. For all seven misses at nine,
B started more than two seconds after even the last usable A mark.
The closest miss was row 1149 at 2.618 seconds. The ceiling applies
only to these observed starts and marks. A timer free to ring between
or beyond clicks would be a different test.

## Where the warnings went

Of 17 warnings, 13 had one or two clicks left (six hits), one came
on the final click (one hit) and three predicted an ending too soon
(one hit). The three false endings were lines 3228, 396 and 1734.
On 1734 B started 183 ms after the warning with A still going.
That hit for B was a miss for A's ending. Of 12 misses for B,
five warnings came too early, four too late and three never came.

All lines count the CSV header as 1. On A lines 46, 1817, 2288 and
3228, B had already started when W01 fired. Nine also caught B after
3235, where W01 stayed quiet. On 2288, B started only 0.071 ms after
nine on the reconstructed clock. A shared mark could look like a win.

* Adding 100 ms to every decision left eight W01 hits against ten
  for nine and ten for hindsight (47.27% vs 63.94% by date).
  This delay tests sensitivity. No travel time is known.
* Giving B exactly its last interval instead of its actual next start
  also favoured nine, 66.06% against 28.79% by date. This control
  contains no new response. Ordinary timing can give the same ordering.
* Dropping one date and refitting left W01 behind nine by 18.94 to
  43.94 percentage points. Without 2 March the rates were 50.00%
  and 91.67%. The five dates offer little precision, with one date
  represented by a single start.
* Removing [52 and 129](../current/ending-sound.md) before selection
  left 8 vs 13 in 19. The separate [second-view](../../tools/coda-pairs.md),
  short-gap and 1 ms coincidence screen excluded 1349, 1734, 1817,
  2288 and 2457, leaving 6 vs 9 in 15 (59.09% vs 86.36% by date).

## What was observed

[Assayag, Gero, Paradise and Diamant's S19A](../../SOURCES.md#s19a-retagged-deployment)
relabels Dominica Sperm Whale Project recordings also used in
[T-2553](w01-focal-listener.md). We used one recorder per development
date, with [T-1632 attachment limits](../../experiments/behaviour-labels/README.md)
derived from [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture)
(CC BY 4.0). Of 3,933 rows, 1,510 fell outside the selected tags,
61 failed label or interval checks and 2,266 failed the opening.
Of 96 candidates, 37 lacked recent B activity, 13 had B already
starting, four lacked history, 13 overlapped and four repeated a
B interval. Five of 25 had unknown follow-up, four with warnings.
Missing annotation cannot show silence. The scored cases span ten
conversation groups on five dates, with 388 usable A marks including
228 possible decisions. These are 20 distinct target rows.

Two checks after scoring qualify the totals. Eleven rows had incomplete
click times. Only A line 396 touched a scored case. It lists 54 clicks
but only the first 40 can be timed consecutively. Its forecast already
had 24 later marks. Dropping this case leaves 8 vs 13 in 19 and no
extra start within reach. Even granting W01 all four unknown warned
cases and nine none, the pooled count could reach only 12 vs 13 in
25 if all other labels stayed fixed. That bound does not address
unmarked earlier starts in scored cases or the equal-date score.

These are forecasts on annotations, conditional on [local roles](../current/one-name.md)
and coda membership being supplied. A recorder cannot establish two
independent voices, direct arrivals or hearing. Neither movement nor
continuous coverage was verified. No change to W01's ending result.
A new test needs independently separated callers and continuous
coverage on fresh dates. On development data first check for starts
too late for nine but reachable from a later click.

## Replay

Codex wrote the [first plan](https://github.com/ormeilu/whales2human/blob/ddcfb630dd97f6956bf762c61ab5877ec146ccdb/experiments/w01-entry/plan.md),
then both programs and pre-score clarifications in `f6fc3b2e3f`.
Synthetic checks preceded the draft. The first data score followed
the draft. Place the [pinned S19A CSV](../../SOURCES.md#s19a-retagged-deployment)
outside the checkout. The dataset has no clear separate redistribution
license. Python 3.11 or newer, standard library only.

```sh
python3 -I experiments/w01-entry/run.py "$D/retag.csv"
python3 -I experiments/w01-entry/check.py "$D/retag.csv"
```

The first lists outcomes by source line and checks history at the
cutoff and alarms with future marks erased. The second independently
reconstructs the B intervals using rational times and lists every
winning click number. The same agent wrote both. Both recover the
same 20 A and B pairs, five date scores and first table totals.
