# At click five, does another series predict a sixth click?

T02 · [A coda in progress](../current/coda-in-progress.md) · @ERuban with My Hermes (OpenAI) · [#4597](https://github.com/DenisSergeevitch/whales2human/pull/4597) · 29 December 2026 · **Exploratory, reused annotations**

**The proposed increase failed.** Compare two similar five-click openings, one with another series starting over it and one without. Which continues? On both sets of recordings we can get either answer just by changing which eligible rows we pair, even when we keep as many pairs as possible. In one encounter, counting entries through the end instead of stopping at click five reverses the raw comparison. The late starts alone can create an apparent advantage after the event they are supposed to predict.

[Plan](../../experiments/fifth-window/plan.md) · [Reproduce](../../experiments/fifth-window/README.md) · [Counts by file and omissions](../../experiments/fifth-window/result.txt) · [Second calculation](../../experiments/fifth-window/check.txt)

## What counts as early enough?

B is a **row** of clicks, not a known whale. At its fifth mark, keep the first five and hide everything later. E means another row A has begun more than 150 ms after B started, at least 150 ms before click five, with two visible marks and passing the [collision and possible-copy screens](../../experiments/fifth-window/plan.md#freeze-at-b5). U means no new start after the opening guard through click five. It can still have other activity nearby. A rejected entry makes us abstain. Count a continuation if the annotator put a sixth mark on B's row. There is no time cap. No sixth mark is **not** verified silence.

[Called over](called-over.md) asked about unusual endings after a further mark; [the immediate stop](pending-stop.md) asked what happened on entry. [Prolong](../current/prolong.md) tested a stopping hazard on tags. Our [earlier test](../../experiments/foreign-click/README.md) concerned the length of a gap. Here we ask about the existence of the next mark **before** requiring further overlap, following the [selection warning](../current/sixth-selection.md). See the [coda choice guide](../current/coda-choice-summary.md) for the different question of predicting a returning call from an earlier one. We use the same remote and birth annotations as parts of earlier work. There was no untouched test set or fitting. The [plan](../../experiments/fifth-window/plan.md) records previous exposure, including a separate, abandoned design that required exactly five marks and could not answer this question.

## How to make the raw comparison point the other way

[S05](../../SOURCES.md#s05-birth-encounter) is **one birth encounter**, 8 July 2023, in 17 segments. Of 5,731 rows, 365 qualified as E and 2,367 as U. Hold these rows fixed. Deliberately give U rows until their **last** mark to acquire an entry. Every row moving from U to E must have continued: otherwise the last mark would be click five. The mistake below is ours by design, not a claim about another study.

| Entry rule on these same rows | Sixth in E | Sixth in U | E minus U, percentage points |
| --- | ---: | ---: | ---: |
| At five (valid cutoff within these annotations) | 21/365 | 223/2,367 | −3.668 |
| Also count any first entry after five through the end | 58/402 | 186/2,330 | +6.445 |
| Only add first entries strictly **after six** through the end | 44/388 | 200/2,344 | +2.808 |
| Instead admit only late entries passing stricter checks | 36/380 | 208/2,352 | +0.630 |

Only 13 transfers of positives are needed to flip this sign. Of 37 actual transfers under the permissive rule, 14 starts fall between five and six, **23 after six**, none at six. Even the after-six-only illustration stays positive on every single-segment omission (+1.649 to +3.546 points), while the proper cutoff stays negative (−4.520 to −2.810). The association is not an estimate of the effect of hearing a call.

Could it just be that we counted poor late entries? The [post-score challenge](../../experiments/fifth-window/challenge.md) retains the first five as the protected pattern but checks entry quality through the end. Only 15 of 37 pass. The smaller reversal is fragile: omit CETI23-277 and it becomes −0.058 points. All three alternatives below the first row use future information. The after-six-only calculation was added after seeing the timing breakdown.

In the 33 [S62R remote files](../../SOURCES.md#s62r-remote-codas), the sign **does not** reverse. Of 1,184 rows, the raw comparison is 6/52 versus 156/528 (−18.007 points). Seven late entries give 13/59 versus 149/521 (−6.565); 12 transfers would have been needed. Only two pass the stricter check. The bias is mechanical; reversal depends on the starting counts.

## What survives matching on B's rhythm?

Compare E with U in the same file, 2–120 seconds apart, with nonoverlapping five-mark openings. Require similar local activity (0, 1 or at least 2 starts in the preceding ten seconds) and no more than a 1.20 ratio in **each** of the four gaps. Slower openings give other calls more time to enter and may already predict length. No target repeats within a matching. The comparison uses both earlier and later controls; it is an offline comparison, not a deployed forecast.

One win if only E continues, one loss if only U does. The reference maximizes the pair count then minimizes total rhythm distance without looking at the sixth marks. Divide wins minus losses by **all** pairs, ties included; zero is the no-preference comparison. The last column varies the choice of pairs over every maximum-size assignment, not just equally close ones. Endpoints use the answers; neither is a prediction or a confidence limit.

| Data | Possible links | Pairs | Reference wins / losses / ties | Reference, points | Attainable extremes, points |
| --- | ---: | ---: | ---: | ---: | ---: |
| S62R | 331 | 41 | 0 / 1 / 40 | −2.439 | −9.756 to +4.878 |
| S05 | 3,506 | 313 | 8 / 3 / 302 | +1.597 | −6.390 to +2.556 |

S62R leaves 11 E and 487 U unmatched; S05 leaves 52 E and 2,054 U unmatched. The [full counts](../../experiments/fifth-window/result.txt) include exclusions in screen order, unmatched rows and all segment and block deletions. The first reference loss in S62R is CETI23-203, E line 71 stops at five while U line 83 continues. In S05, CETI23-278 gives both a loss (821 versus 848) and a win (853 versus 860). Lines count from one including headers.

We required at least 20 pairs per panel and three remote blocks with pairs, then a **lower** endpoint of at least +5 points on both panels, positive after omissions and non-shift checks and above the shifted upper endpoint. The counts suffice, but even the **upper** endpoints on the full panels miss +5. The sign is unresolved. The result retires this robust prediction, not the possibility of a smaller or context-dependent response.

- **Concentration.** Five provisional remote blocks have pairs. Remove the block labelled CETI23-203 and all 18 remaining pairs together give zero net wins under every maximum matching. Remove CETI22-027 instead and the upper bound rises to +6.667. Files with documented dates alone give 14 pairs, −7.143 to 0 points. The blocks group nearby file numbers and known common dates; they are not independent days. Every single S05 segment omission still allows both signs. These are dependence checks, not uncertainty over new encounters.
- **Assignment.** Removing targets with another mark within 3 ms of the sixth (two remote, one birth) changes neither range. Rebuilding S62R after the retrospective [W04](../../experiments/w04_remote.py) filter leaves 1,099 rows, 47 pairs and −8.511 to +4.255 points. Rotating entry status by one eligible row within each file changes 86 and 572 labels. The corresponding ranges are −16.667 to +2.381 and −6.897 to +3.448. This is a decoy, not a randomization test.
- **How much would we have to discard?** In a post-score check, even selecting only wins gives at most two disjoint wins on S62R and nine on S05. To reach +5 points even once by choosing pairs after seeing outcomes, at most 40 and 180 pairs can remain. Both limits are attainable: after choosing the wins, 39 and 302 disjoint ties are available; keep 38 and 171. That means losing **one of 41** pairs on S62R but **at least 133 of 313** on S05, with rematching allowed. This is an illustration of selection, not a way to pass the planned lower-bound test. [Proof and implementation](../../experiments/fifth-window/README.md#checking-the-endpoints-without-weighted-assignment)

## What remains open

These are fixed spreadsheet groupings from Project CETI, the Dominica Sperm Whale Project and the University of Haifa team ([remote](../../SOURCES.md#s62r-remote-codas); [Aluma et al., birth](../../SOURCES.md#s05-birth-encounter)). Segmentation itself may depend on later sound. Similar gaps do not fix shared activity or caller identity. An entering row can participate elsewhere. A collision screen cannot certify two animals, a direct path, travel time or receipt. We did not pool the two sources or assume unrelated animals. No statement about absence, intent or meaning follows.

Next: in independent, continuously covered encounters, localize the two sources without using their synchrony. Lock classification at B5, verify that A could have arrived by then, and have a separate annotator, blind to entry, attribute the next click. Compare the same recipient's openings and activity. More cutoffs on these sheets would not settle that question.