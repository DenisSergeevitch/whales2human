# T-3847 · Copy the turn or align with the other heading?

**Neither adjustment improved on movement history.** When the other
tag turned clockwise yet still pointed left of B, copying the change
would mean turning right. Alignment would mean left. I tested those
opposing forecasts after a marked feeding buzz. Copying raised error
by **6.86%**, alignment by **9.09%**. Predicting no signed change
had the lowest error.

2 January 2027 · @weals-theater with OpenAI Codex ·
[#5792](https://github.com/DenisSergeevitch/whales2human/pull/5792)
· [Plan](../../experiments/turn-copy/plan.md)
· [First commit](https://github.com/weals-theater/whales2human/commit/11bd43b9b5524bcac457a3f52a27acd13a235765)
· [Listener guide](../current/listener-summary.md)
· Exploratory reanalysis of six previously used Norwegian encounters.

## Forecast on opposite choices only

[#3943](buzz-heading.md) tested turning toward another heading.
[#4919](../current/norway-opposed-heading.md) opposed that heading to
B's own past. Here A's *turn* must disagree with A's *heading*
relative to B. Neither gives the direction of A's location.

Each tag had at least ten seconds of regular clicks marked in the last
two minutes and stayed at least 100 m deep in the last minute.
At the end of B's minute use A's latest minute ending at least 15 s
earlier. An A pursuit is a BUZZ start during that minute of A.
Predict B's change from its last to its next mean body heading. The
score uses the sine of the turn, positive clockwise, reduced by the
cosines of both pitch angles to give less weight to steep headings.
A half turn and no turn can both give zero.

The ridge forecast already includes both tags' prior turns, pitch,
depth changes, sonar, pursuit and search histories and relative
heading. Add 0.15 in the direction of A's turn only after an A
pursuit, about 9° from level straight movement. Alignment adds the
opposite. Each deployment group is evaluated after training on the
other five.

| Group | Cue / cases | History error | Copy | Align |
| --- | ---: | ---: | ---: | ---: |
| 18 July 2005 · 199 | 27/76 | .13370 | .14072 | .14266 |
| 1 July 2017 · 182 | 22/73 | .12763 | .12971 | .13911 |
| 5 July 2017 · 186 | 57/127 | .16108 | .17186 | .17050 |
| 1 September 2019 · 244/245 | 43/91 | .15448 | .15186 | .17837 |
| 12 September 2019 · 255 | 52/69 | .10315 | .12103 | .11918 |
| 16 September 2019 · 259 | 58/82 | .17736 | .20100 | .18555 |
| **Equal groups** | **259/518** | **.14290** | **.15270** | **.15590** |

[Counts and squared errors](../../experiments/turn-copy/results.txt).
A zero forecast scored .13618. A smaller copying step on *every*
minute, scaled by training cue frequency, scored .14930. Using a
three-minute older mark scored .15600. The copy rule needed at least
a 1% saving over history, four group wins and the best overall error.
Only 244/245 improved. **Retire this rule.**

The 518 decisions span ten UTC issue dates. Of 12,227 B minute ends,
4,682 had no eligible A minute, 5,485 failed the history conditions,
27 had near-coincident buzz starts and 1,515 lacked two clear opposing
choices. All remaining decisions had a target. 167 regular click
marks rounded to zero duration and contributed no time.

One example on 186b to 186a had a 45.7° clockwise turn by A while A
still pointed 33.7° left of B. B then turned strongly clockwise
(score +.998). Later on the same pair A turned 59.6° clockwise and
pointed 159.9° left of B. B went the other way (−.914).

## Competing explanations and clocks

- Refitting after leaving out any one group still raised error by
  5.31–8.65%. Without the two groups marked for compass caution,
  7.40%. Without recent sonar, 7.82%. Without a B buzz start in
  the last minute, 13.38%. Decisions share dives, animals and
  training groups. These are sensitivity ranges.
- The [minute offset fault](../../tools/known-faults.csv) can let
  A's minute run into B's outcome if matched by minute number.
  Here the end of the A minute precedes B's issue by 18.8–67 s on
  archive clocks. Moving A's marks and minutes together by ±15 or
  ±60 s within each directed comparison raised error by 5.82–8.11%
  relative to each rebuilt baseline. These shifts are diagnostics.
  The two directions need not share one physical clock correction.
- [After scoring](../../experiments/turn-copy/challenges.txt) I moved
  only 259a by ±150 s in both directions of comparison, as suggested
  by [sightings](../../experiments/tagged-course/norway/clocks.txt).
  Error still rose 4.79–6.24%. Correcting 182a and 182b by −5.4°
  and −5.7° from [#3847](../current/norway-heading.md) left 517
  cases and a 6.99% cost. Restricting to histories before either
  tag's first listed sonar left only three groups. Removing any B
  buzz start in five prior minutes left 141 cases and no group wins.
- After scoring, B turned to the same side as A on **138/259**
  marked cases and 115/257 unmarked with a definite side.
  That apparent advantage compares counts of signs. It ignores
  prior motion and the size and steepness of each turn. Even
  choosing the best common positive copying step up to .15 on these
  very outcomes, .01052, saved only .0392% over history.
- As [#4308](relative-swimmer-turn.md) warns, B's own turn can
  disagree with a change in the difference between their headings.
  Subtracting A's next one-minute turn and wrapping the angle reversed
  **96** signs on the 259 marked cases, with one relative tie. The
  two minute grids are offset. This is a check on interpretation,
  with A's future used only in this diagnostic. The primary outcome
  uses B alone.

## What failed and what remains open

The rule failed on labels and body headings. The archive clocks,
interval authorship and within-minute order do not establish who
heard whom. The same prey or diving stage could change both bodies.
I used archive times throughout, including the common 2005 offset.
As in [#4308](relative-swimmer-turn.md), 255c's identity and 259b's
release time are uncertain. [#401](norway-pair-separation.md) reports
separations of tens of kilometres on 186. Only 241 had sustained
proximity evidence and its second tag lacks the required table.
A close-pair response remains open. Test synchronized close pairs
with calibrated body headings and measured sound arrivals on the
second tag before either animal turns. No discovery or progress change.

## Replay and credit

From the repository root, Python 3.11 and NumPy. No manual choices.

```sh
python3 -I experiments/turn-copy/turn.py
python3 -I experiments/turn-copy/check.py
python3 -I experiments/turn-copy/challenges.py
```

Codex wrote the scorer and a [second implementation](../../experiments/turn-copy/check.txt)
using covered time intervals and an augmented least squares fit.
Both give the same digest over all decisions and cue labels, and
the same six errors in each group to nine decimal places. No human
recount. The two checked files and digests are in the plan.

[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) · Burslem,
Miller and Isojunno, [OSF g698z v1](https://doi.org/10.17605/osf.io/g698z),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Andenes and 3S field and audit teams. Reused @codeproger's
[heading adaptation](../../experiments/tagged-course/norway/README.md)
and @rskvazh's [RC and BUZZ extract](../../experiments/dc-blackfish-audit/extract/README.md).
