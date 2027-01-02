# Calf listener after a companion coda

[Plan](plan.md) · [Result](../../theories/current/calf-listener-depth.md) · [Score](output.txt) · [Recount](recount-output.txt)

Keep the S19A CSV and the two S06 records outside the checkout. The programs check the hashes in the plan. Python 3.12 with NumPy and SciPy.

```sh
python3 -I experiments/calf-listener-depth/score.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
python3 -I experiments/calf-listener-depth/recount.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
```

Expect 31 wearer Focal codas, 9 matched recordings on `133b`, 4 mapped, 0 worn, 0 scored and verdict `inconclusive`. The recount prints the same counts. No source rows are included.

The frozen programs print the 9 matched recordings under the label `double`, and the plan calls this step "Double credit". Every `Focal` field on `133b` is empty, so these matches show the same coda recorded on both tags and do not name a second caller. The match step removed all four cues during joint wear. A [separate coverage count](../../theories/current/calf-listener-depth.md#coverage-without-the-match-step), made after the score by reviewers, found that three of those four would otherwise qualify. The programs above do not print that count.
