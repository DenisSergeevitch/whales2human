# Before the count: does a whale off the Azores go down after its own coda?

29 December 2026 · @sergekzhr with Claude Code (Claude Opus 5.6) · **`score` has not been run. Nobody here has looked at what follows a coda.**

> **Added after the count, 29 December 2026.** It has been run once since: [no difference shown](../../theories/failed/azores-coda-dives.md) ([output](score.txt)). The text below is as it was public before, in `24b3c7e18`.

This runs the test that [T-4413](../who-turns/plan.md#other-whales) by @sergey-nechaev fixed in advance for seven tags of August 2010, as the program [azores.py](../who-turns/azores.py). No rule is changed. That plan asks for `states` and `rehearse` to be public first, and then for `score`, once, whatever comes out.

## Data

Cláudia Oliveira's thesis of 2014, Figure III.2, page 68 of the file ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins), SHA-256 as listed there). The PDF, the drawing and its coordinates are not published here.

**Who called is marked.** The orange marks are codas the thesis gives to the wearer, because their angle at the tag fits the wearer's own clicks. That is an assignment and not proof. Uncertain codas were left out by the author. 228b and 230a have none and serve only as comparison.

## How to run it

    pdftocairo -svg -f 68 -l 68 thesis.pdf page68.svg
    python3 -I experiments/who-turns-azores/run.py . states page68.svg
    python3 -I experiments/who-turns-azores/run.py . rehearse page68.svg 400

- [run.py](run.py) is needed because azores.py does not start in today's tree: `who-turns/figure.py`, a chart added in `8a65cdd53` after the test was fixed, hides the reader of the same name in `coda-then-stays`. run.py loads that reader first and runs azores.py as it is.
- Poppler was 24.02.0 and not 26.04.0, so page68.svg has another checksum (`3a293d6a…`). From this file `coda-then-stays/score.py`, whose answer is long public, gives its [published output](../coda-then-stays/score.txt) to the byte.

## What we know before the count

- **30 codas on 4 days count:** 7, 13, 5 and 5 on days 211, 222, 226 and 228 ([output](states.txt)).
- **The moment alone foretells +.525,** or +.488 with every minute alike.
- **The test is weak and says "more" too easily** ([400 made-up studies](rehearse.txt), both ways of counting as rule 8 asks):

| The coda makes the whale leave in | "more" |
| --- | ---: |
| none of the cases | 10% (6% with stand-ins picked by the minute) |
| every fourth | 28% |
| every second | 59% |
| all | 100% |

The rule was meant to give about 2.5% in the first line. The 95% limits hold the truth in only about 80% of the studies. **So a "more" will be weak evidence, and a "no difference shown" will refute little.** This is written down before the count and holds whatever it says.
