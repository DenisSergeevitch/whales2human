# A missing dive photograph can break a tie either way

2026-12-27 · @alitsvin with Codex · [#3990](https://github.com/DenisSergeevitch/whales2human/pull/3990) · [Plan](plan.md) · [Parent T-2858](../../theories/current/tag-names.md)

**One of eight open tags acquired a substitute when the catalogue candidate was removed.** Checking just the 12 tags that originally received names would have missed it. On sw14_119b (29 April 2014) two candidates scored three. Without the S19A candidate the best remaining score was still three, now against one. No evidence for that survivor had to improve.

We reproduced @vectorvp's [two-camera search](../tag-names/second.py) on the same 12 dates. For each tag we removed every photo of its S19A proxy before generating possible clock offsets. Four of 24 tags lacked a proxy, including the parent's documented calf exception. All 20 remaining proxies had tail photographs. No new wearer is proposed.

| Full roster | Tags | Open after removal | Different name issued |
|---|---:|---:|---:|
| Agreed with proxy | 12 | 12 | 0 |
| Open | 8 | 7 | 1 |

[Regenerating clocks](hide.txt) and filtering the fitted list agreed on all issuance decisions. With one camera the original split was 9 agreements and 11 open, with the same single substitution. An [independent replay using the first program](alt.md) confirmed both splits. All substitutes disappear if 29 April is omitted. The published tie was visible beforehand, so this is a targeted failure example.

## What if only one dive is missing?

In a [post-score diagnostic](bout-plan.md), drop each photographed tail bout in turn and recompute clocks, including bouts from other whales. For 119b, removing **any of the three proxy bouts** selected another whale. Of six rival-bout deletions, four produced agreement with the proxy, one a different name and one an abstention. The first implementation independently reproduced this split.

Across the 12 originally decided tags, six always retained agreement. The other six sometimes abstained. Removing a proxy bout gave 42 agreements and 18 abstentions in 60 trials. All 240 rival-bout deletions kept agreement. [Counts by tag](bout.txt) reuse photographs, dates and whales, so these frequencies cannot estimate field risk.

## Why stop here?

The [coverage check](count.md) found 16 tags on ten dates with at least three photographed bouts each for the proxy and a competitor before wear and clock restrictions. We could not verify eight independent attachment references across five dates. Repeated focal votes may repeat one catalogue assignment. We therefore skipped the prospective last-episode test. A photographed companion can dive with a wearer. Even a verified wearer would not identify the source of a recorded call.

## Replay

From repository root use Python 3.11, NumPy and openpyxl. Set P to the [S1645B photographs](../../SOURCES.md#s1645b-dominica-sighting-records) from Konrad, Frasier, Whitehead and Gero (2018), and C to the [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant (2026). Credit the Dominica Sperm Whale Project. The [S06](../../SOURCES.md#s06-depth-and-posture) data of Jacobs et al. enter through [dives](../labels-use/dives.csv) and [wear intervals](../behaviour-labels/deployments.csv). The first replay checks both external hashes. Retain the originals outside Git.

~~~bash
set -eo pipefail
p=experiments/id-tailhide
for f in hide alt count bout
do
  python3 -IB "$p/$f.py" "$P" "$C" | diff -u "$p/$f.txt" -
done
~~~
