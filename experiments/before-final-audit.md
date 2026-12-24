# T02 #1325 · Stress tests after the first run

The [plan](before-final-plan.md) and [first scorer](https://github.com/artkruglov/whales2human/commit/36963d13ce2750feed2a4620016d233ee952ff5e)
gave only one qualifying post-end start in the later motion sample.
Keep that result and the original threshold. The following checks are
descriptive. They cannot rescue the forecast. They address a different
risk, that the apparent early entries are boundaries or source errors.

- For each of the 81 early S19A and 27 early May windows without the
  motion requirement, move B's first click to its second and A's last
  to its penultimate. Require a positive remaining lead. Count unique
  B starts, check each date and name any later exceptions. A false first
  click or a missed direct path may reverse the order. The direct-path
  comparison is conditional as in [#81](../theories/current/two-tag-order.md).
- In S19A look for the same two series with complementary focal labels
  on a different tag that day. Both need unique gap matches (at least
  three clicks, equal length, all intervals within 2 ms), no disputed
  credit on any of the four rows, the same REC within that other tag
  and B starting inside A there too. No subsecond agreement used for
  finding matches. Apply the two-boundary change on both recorders.
- In May use the first audio channel. Require a peak of absolute sample
  differences within ±4 ms of each of A's first, penultimate and last
  and B's first and second clicks. Require at least three times the
  median of peak heights in 12 equal windows centered 16 to 56 ms
  away in 8 ms steps on either side. Reject clipped windows and any
  checked click within 8 ms of a mark on another row. Retain the strict
  ordering with 8 ms spare. Repeat moving all searches by ±24 ms.
  This checks timing of peaks only. Report removing the two disputed
  May excerpts. No tuning on failures.
- Check all S07 files against the **2.5 s** extent required here.
  The first scorer reused #1225's 21 s coverage printout, irrelevant
  here. Keep S62R and S07 separate from role-labelled opportunities.
  Check all S62R time sheets for possible anonymous late overlaps using
  the A duration, coverage and 0.5 s decision time alone.
- Rebuild S19A and S06 independently, verify motion from sample times,
  counts and test predictions. Clip future marks to check all provisional
  features, keeping the provided retrospective roles fixed. Summarize
  opportunity losses by date and tag.

After the +24 ms search passed more windows than the marked time,
compare those same three searches on other May onsets in all 30 files.
Exclude onsets within the early windows or within 84 ms of another
row’s click. Count repeated views only as signal checks. No realignment.
