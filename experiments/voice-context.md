# Three local role switches leave the spectral comparison inconclusive

[Plan af1fac41](voice-context-plan.md). In 3,933 S19A rows there
were 776 adjacent other-to-wearer pairs within a recording and bout,
160 after timing, role and overlap checks, 121 with manual categories
and 112 with automated categories after assignment and metadata checks.
Compare consecutive eligible replies of the same type within 180 s.

**Insufficient support.** Two of the three scored manual switches flank the same role 5 call (458 → 464 → 489). Even the pooled 0/4 permits a rate up to 60% under an independent exact 95% interval. Only two of 65 manual groups had both local
role switches and repeats. In Atwood's bout 27 on 2 March 2015, rows
458, 464, 489, 501 and 504 all had i for 1+1+3. Prior roles were
2, 5, 2, 2, 2. In LadyO's bout 1 on 24 April 2016, rows 3453, 3455,
3457 and 3463 all had a for 3D. Prior roles were 2, 2, 2, 3.
Within each date, the rate difference was zero. Automated labels
supported three of 60 groups and gave zero on both dates as well.
Omitting either date leaves zero.

Pooling unmatched groups descriptively gave 0/4 changes after a
switch vs 2/52 after a repeat, and 0/4 vs 3/48 with automated labels.
Adjacent comparisons can reuse calls. Only eleven preceding calls
had a candidate sender under the [#158 procedure](../theories/current/partner-switch.md).
Five paired transitions had two such assignments. All five repeated
the candidate sender. **No identified partner switch qualified.**
The identity question requires independently localized trios with
multiple partners in the same bout. Local role changes can split a
single caller. Stable recording conditions can also explain agreement.

## Replay

Use Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
at ../inputs/Assayag/roles.csv and Beguš et al.
[S58B](../SOURCES.md#s58b-spectral-labels) at ../inputs/S58B/codamd.csv
and ../inputs/S58B/codasp.csv. See [input commands](https://github.com/alitsvin/whales2human/blob/07c391cab9b3c21ecf8b2cf8a16fdcf5560e0bac/experiments/spectral-imitation.md#replay).
From this worktree use Python 3.11, NumPy 2.3.5 and SciPy 1.17.1.

```sh
../inputs/env/bin/python -IB experiments/voice_context.py ../inputs --details
```

Exploratory work by @alitsvin with Codex. A subagent designed
and ran the test. The parent agent repeated the calculation on the
same previously studied data. No independent replication.
