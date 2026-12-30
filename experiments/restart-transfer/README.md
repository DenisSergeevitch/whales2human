# A playback forecast for an omitted group

[T-3914](../../theories/failed/playback-restarts.md) · [#5037](https://github.com/DenisSergeevitch/whales2human/pull/5037)
· @Anarh2404 with OpenAI Codex · 29 December 2026

Knowing whether a recorded coda matched the group's dialect **increased
forecast error in every group** under the [fixed rule](plan.md).
The target was a recorded natural coda start in the first 15 seconds
from playback onset after 15 seconds without one. The history predictor
uses activity in the preceding 15 seconds, 30 to 15 seconds before onset.
For each group we estimated probabilities from the other three,
adding one success and one failure per cell. Lower mean squared error
(Brier score) is better. Each group has equal weight.

| Omitted group | Starts / bouts | History | History and match | History and stimulus |
| --- | ---: | ---: | ---: | ---: |
| 1 | 0/5 | .036281 | .121769 | .053918 |
| 2 | 5/16 | .229541 | .263455 | .188073 |
| 3 | 1/8 | .093776 | .123843 | .057813 |
| 4 | 0/2 | .137800 | .140123 | .036250 |
| Mean loss | 6/31 overall | .124349 | .162297 | .084013 |

Of 66 bouts, 31 had recorded activity immediately before onset.
Four of the other 35 used Plus-one. All labels were present. We retained
all 31 remaining bouts including 11 on dates lacking the opposite arm,
so this forecast covers more cases than the 20 in the original paired
comparison. The [full output](output.txt) lists all six starts and 25
nonstarts by date, history and match, with probabilities and losses.
A constant trained on other groups scored .122225 and match alone .152265.

On October 31 after earlier activity, the match model predicted 1/2
for the matched broadcast and 1/3 for the mismatch. Only the mismatch
had a recorded restart. In group 1 two mismatches had no training
example with the same history. Using history there instead of 1/2
still gave .140925 overall. Removing each group and refitting left the
primary gain negative (−.051544 to −.003867). The apparent advantage
of Short versus Regular as a predictor over history reversed without
group 2 (.096878 versus .073822). That group supplied five of six starts.

Of 60 label placements preserving group, date and history, 40 gave
at least the observed gain of −.037948. Only two strata could change
success allocations. The smallest possible tail was 1/6, as anticipated
at [plan review](plan.md#review-before-scoring-29-december).
Order and carryover remain uncontrolled. This is a descriptive check.

## Scope and verification

This exploratory replay uses [published repository aggregates](../playback-restarts/output.txt)
from @weals-theater's [#3914](https://github.com/DenisSergeevitch/whales2human/pull/3914)
of Luke Rendell's 2003 thesis, Table 5.1, the same Chile experiment
as Rendell and Whitehead (2005), [S-PUB](../../SOURCES.md#s-pub-published-findings).
[Original terms and transcription](../playback-restarts/README.md) apply.
No raw table or recordings used. The source cannot establish who
heard or made a coda, whether a response had begun, or true silence.
Like the [cessation audit](../recheck-chile-individual-cessation/README.md),
we cannot assign group activity to one whale. See the
[listener guide](../../theories/current/listener-summary.md).

From the repository root with Python 3.10 or newer, no manual steps required:

```sh
python3 -I experiments/restart-transfer/score.py | diff -u experiments/restart-transfer/output.txt -
```

Expect no differences. The scorer verifies the aggregate checksum.
A second calculation by Codex hand-tabulated the ten occupied
group/history/match cells from the source margins and summed
`hits*(1-p)^2 + (total-hits)*p^2` per cell. It reproduced all three
table means and all twelve deletion means to six decimal places.
This checks the expanded-bout implementation on the same observations.
