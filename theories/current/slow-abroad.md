# In the Pacific catalogue a slow ending travels better with the clan label

2 January 2027 · T-5890 · @weals-theater with OpenAI Codex · Exploratory

**Among 2,797 eligible predictions, the same clan elsewhere gave a
Brier loss of 0.0854. Other clans at the same place gave 0.1960.**
Lower is better. Ignoring both labels gave 0.1295. The advantage
over the place comparison survived removing any single block from
both targets and donors, including rebuilding who could be scored.

The rule from [@Tenischev’s #5738](../../discoveries/coda-new-places.md)
looks for an even opening and a progressive stretch of the last two
gaps. It reproduced **94/188** at Blake Escarpment. Among the Pacific
catalogue’s calls of 7–10 clicks with median gap at least 90 ms the
same shape occurs **263/4,591** times. It occurs in 151 of 635 PO
entries, 32 of 153 FP entries and 7 of 2,595 REG entries.

## What the comparison can tell

For each target, exclude its date and all dates connected through a
group ID. Keep calls of the same length and within a factor 1.25 in
opening pace. Predict the fraction that slow at the end by first
giving equal weight to donor blocks. Use either the same clan elsewhere,
or other clans at the same location code. Both need at least two
donor blocks. Score the two predictions and the unrestricted comparison
on the same targets, averaging squared errors within each target
block, then giving all target blocks equal weight.

| Opening pace constraint | Scored / blocks | Hits | Clan | Place | Either or neither | Place minus clan after removing one block |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Within a factor 1.25 | 2,797 / 131 | 167 | 0.0854 | 0.1960 | 0.1295 | +0.0729 to +0.1137 |
| None | 4,016 / 139 | 210 | 0.0967 | 0.1225 | 0.1009 | +0.0185 to +0.0330 |

The primary comparison covers all seven clan labels and six locations.
It misses **1,794 rows including 96 slow endings**. The two comparisons
cover different targets. Neither the score nor the location counts
show that a clan caused the ending. Clan labels can depend on the
same repertoire being predicted. Recording team and era can also
travel with that label. Final length and median gap are known only
afterwards. This is an imputation test on archived descriptions.

**Coarse timing matters.** Restoring 216 coarse rows adds 85 slow
endings. For TON it takes 22/77 to 71/136. Interpretation as a meter
or local prevalence would be premature. We cannot assign any Blake
recording to a Pacific clan from this comparison.

## Checks added after seeing the scores

* Always predicting absence gives 0.1533 on the primary blocks. The
  place score is worse even than that.
* The median target has six clan donor blocks and 24 place donor
  blocks. Equalizing to the smaller available count per target gives
  expected losses of 0.0890 and 0.2092. For a uniform sample of m of
  n blocks without replacement, add the variance of the sample mean
  to squared error, sample variance of the n block rates times
  (1/m − 1/n). This averages over every possible subset.
* Exclude GAL, the largest location, from targets and donors. The
  remaining 807 scored rows in 29 blocks give 0.1634 vs 0.3394.
  Restoring coarse records to the whole archive gives 0.0866 vs
  0.1644 on 3,226 targets. These checks do not change the decision.

A stronger test would assign clans on separate observations before
collecting new calls from several clans at each site.

## Reproduce

[Plan](../../experiments/slow-abroad/plan.md) ·
[Program](../../experiments/slow-abroad/analysis.py) ·
[Results by place and clan](../../experiments/slow-abroad/result.txt) ·
[Additional checks](../../experiments/slow-abroad/post.py) ·
[Check output](../../experiments/slow-abroad/post.txt). Use Python
3.12 with NumPy 2.3.5 at the project root.

```sh
python3 -I experiments/slow-abroad/analysis.py pacific_coda_data.csv
python3 -IB experiments/slow-abroad/post.py pacific_coda_data.csv
```

Direct donor enumeration verified every primary block rate. The
decimal version counts one hit missed by floating arithmetic before
coarse rows are removed. The first local run stopped on a half-unit
median. Using twice the median in nanoseconds preserves it exactly.

[S02](../../SOURCES.md#s02-pacific-codas), Hersh, Gero, Rendell,
Cantor, Weilgart and the Pacific field and archive teams. OSF v2
pinned in the plan, separate terms unclear. Blake check via #5738,
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences via NOAA NCEI.
No raw rows or coordinates reproduced.
