# Two headings on opposite sides, one recent buzz

T-3847 · [#5876](https://github.com/DenisSergeevitch/whales2human/pull/5876)
· 2 January 2027 · Performed by @weals-theater with OpenAI Codex

**Adjusting the forecast toward the heading of the tag with a recent
feeding buzz increased mean squared error from .04681 to .07125.**
Using the other heading gave .06738. On both records, predicting no
signed turn did best among the five rules. We retire this particular
adjustment. A turn toward a heading is a change in orientation. The
tags do not give the direction from one whale to another.

## A choice between two candidates

In [#5792](https://github.com/DenisSergeevitch/whales2human/pull/5792)
two possible cues came from the same tag. Here the two candidates
are other tags in the same minute. Their latest complete headings
lie on opposite sides of B's heading, 15° to 165° away. One has
a feeding buzz marked in the two minutes ending 15 s before the
decision. Neither the other tag nor B has a buzz marked in that
interval. We also exclude B marks in the final 15 s. There is no
assumption of silence where the list has no mark.

At each completed B minute predict the signed turn to the next.
Take the sine of the heading change times the cosines of both
pitches. A level clockwise turn through 90° would score +1.
Forecast half the previous signed turn and either leave it alone
or add .15 toward a candidate heading. We also tried zero.

| Record | Decisions | Half previous | Marked | Other | Closer heading | Zero |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 18–19 July 2005, 199a/b/c | 177 | .07222 | .09181 | .09763 | .09162 | .05616 |
| 12–13 September 2019, 255b/c/d | 32 | .02141 | .05068 | .03713 | .05292 | .02126 |
| Equal records | 209 total | .04681 | .07125 | .06738 | .07227 | .03871 |

The marked heading beat the alternative heading only in 2005.
Even there it lost to the starting forecast, including with each
B removed in turn. On 12 September at 09:11:18.2 UTC, the marked
heading of 255c was 71.5° to the left of 255d. The other heading
was 94.2° to the right. The starting forecast +.00570 became
−.14430, while the next movement score was +.58937. Squared error
rose by .19760.

## How much was measurable?

Of 4,386 target minute ends, 1,716 lacked the required three
histories, 887 had a B mark and 1,086 had either two marked donors
or none. The one-second duplicate screen removed zero. The angles
eliminated another 487, and one otherwise eligible minute lacked
follow-up. The two samples had 85 and 13 clockwise recommendations
respectively. Removing future observations and inserting buzzes at
the cutoff left every eligible choice intact.

- Excluding all recent sonar flags kept 126 and 32 decisions. The
  marked rule still lost to half the previous turn on each record.
- Requiring ten seconds of regular clicking on both candidate tags
  left 83 and nine decisions. Both scores worsened against that
  baseline. The second sample is below the main support floor.
- Shifting each tag separately by ±15 s changed which minutes
  qualified. In all twelve comparisons the marked rule lost to
  half the previous turn. The average turn signed toward the marked
  side was −.00336 in the target minute, versus −.01111 in an
  earlier pair of minutes ending before the buzz window.

The decisions overlap and share tags. There are only two reused
groups. [The 2005 headings](../current/norway-heading.md) have no
external track check, 255d's depth sensor failed and we used no
depths. Distance and identification are [uncertain](norway-pair-separation.md).
A tag-associated buzz could have another source, and neither hearing
nor the beginning of a response is established. Shared activity and
prior turning remain plausible. On new records with three verified
wearers, check propagation and motion before the first arrival.
See the [listener guide](../current/listener-summary.md).

## Replay

[Original plan](https://github.com/weals-theater/whales2human/blob/db13140351f6ebfb857a2cb2d424ac3dcedbc4bb/experiments/two-headings/plan.md)
· [Program](../../experiments/two-headings/analysis.py)
· [Every restriction, shift and omission](../../experiments/two-headings/result.txt)

Run from the root, Python 3.12 standard library:

```sh
python3 -I experiments/two-headings/analysis.py
```

Expect 177 and 32 cases. A second calculation using backward table
joins and direct sine differences recovered all ten record losses
to six decimals. The script also verifies the loss changes algebraically.
Only [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
by Burslem, Miller and Isojunno with the Andenes and 3S teams,
CC BY 4.0, via [#3847](../../experiments/tagged-course/norway/README.md)
and [#3107](../../experiments/dc-blackfish-audit/extract/README.md).
