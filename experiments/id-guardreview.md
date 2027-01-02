# A shorter exclusion helps select one extra peak after the first 13

Post hoc [plan](id-guardreview-plan.md) · [Code](id_guardreview.py) · [Decisions](id-guardreview-seconds.csv) · [Files, dates and exclusions](id-guardreview-summary.csv)

**The planned comparison passed on all three reused panels.**
Keeping the first 13 peaks intact avoided the displacement cost
seen in [guardcost](id-guardcost.md). A shorter exclusion for
one extra offer recovered more additional clean marks than
continuing the original list. The yield was low on full worksheet
grids, with just 1.27% of extra offers matching on Remote and
0.97% on S04, compared with 14.79% on the selected S07 clips.

## One additional position per full second

Freeze 13 peaks at 10 ms exclusion. Compare rank 14 with the
highest admitted peak from a separate 4 ms run strictly farther
than twice the tolerance from all frozen peaks. On S07 use 176
frames at 44.1 kHz. A candidate may be rank 14 in both approaches.
Every second received one offer per approach, with no labels
used in choosing it. Baseline and alternative coincided at the
same sample in 24, 417 and 506 seconds, respectively.

| Panel | Seconds | Initial clean hits | Rank 14 additions | Short additions | Short wins / losses / both hit | Short unmatched |
|---|---:|---:|---:|---:|---:|---:|
| S07 |257|861 / 1116|2|38|38 / 2 / 0|219|
| Remote |3702|5309 / 5618|14|47|39 / 6 / 8|3655|
| S04 |3712|3915 / 4382|19|36|22 / 5 / 14|3676|

Of the short additions, 37, 39 and 21 respectively would have
been entirely suppressed by 10 ms even without a rank cap. This
distinguishes the effect from simply extending the list.

## Dependence and scope

| Panel | Net below four clean marks | Net at four or more | Net after omitting one date group | Positive / negative groups |
|---|---:|---:|---:|---:|
| S07 |+22|+14|+20 to +36|6 / 0 of 9|
| Remote |+22|+11|+17 to +34|9 / 3 of 23|
| S04 |+12|+5|+6 to +11|2 / 0 of 2|

Ties account for the remaining groups. Some Remote groups use
filename proxies. CETI23-223 alone contributed 16 of 33 net extra
hits on Remote. The two S04 dates contributed 11 and 6. Repeated
seconds and incomplete worksheets preclude treating offers as
independent trials or unmatched peaks as spurious sounds. The
test counts positions, without measuring review time. It does
not assess speaker identity. A fresh set with human review of
the unmatched offers would test practical value.

## Replay

Use the audio, worksheets and Python environment of guardcost.
The `base_id` and `extra_id` fields refer to the one-based clean
mark IDs in [guardcost](id-guardcost.md) within each second.
An empty ID means no match. The rank is one-based in the shorter
peak list. Candidate positions and annotation times stay local.
For a matched extra, zero wide rank means full suppression.
The replay verifies the two first-13 lists and all initial counts.
A separate lookup of the recorded ranks in guardcost's complete
mark table reproduced both sets of hits on all 7671 seconds.

```bash
set -eo pipefail
python3 -IB experiments/id_guardreview.py ../inputs experiments/id-sharedmarks-anchors.csv experiments/id-nameguard-seconds.csv experiments/id-rowguard-seconds.csv experiments/id-guardcost-seconds.csv
git diff --exit-code -- experiments/id-guardreview-*.csv
```

Use the regenerated [guardcost grid](id-guardcost-seconds.csv)
as the final input. The [output](id-guardreview-seconds.csv) has SHA-256
`ddcb8545954affbd8cf5e1db6802726fe2934861895ec094fbf41b5f8872c267`.
