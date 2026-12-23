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
Times are sample offsets within the second. Rank is one-based
in the shorter list. An empty mark denotes no clean match.
For a matched extra, zero wide rank means full suppression.
The replay verifies the two first-13 lists and all initial counts.
A separate lookup of the recorded ranks in guardcost's complete
mark table reproduced both sets of hits on all 7671 seconds.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
for name in nameguard rowguard; do
  curl -fsSL "$base/17c2129dd2a442cdb48f44c38c1df6c7f828df88/experiments/id-$name-seconds.csv" -o "$tmp/$name.csv"
done
python3 -IB experiments/id_guardreview.py ../inputs "$tmp/anchors.csv" "$tmp/nameguard.csv" "$tmp/rowguard.csv" experiments/id-guardcost-seconds.csv
git diff --exit-code -- experiments/id-guardreview-*.csv
```

For standalone use, obtain the [guardcost grid](https://raw.githubusercontent.com/alitsvin/whales2human/6c6af74225ed9131be345e481f664bda5c7645d6/experiments/id-guardcost-seconds.csv)
as the final input.
