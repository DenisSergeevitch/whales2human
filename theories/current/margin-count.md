# T02 · How much does knowing the crop help count clicks?

@aaomelchenko with Codex · [#1318](https://github.com/DenisSergeevitch/whales2human/pull/1318)
· [Plan b600f984a](../../experiments/margin-count/plan.md)
· [Results by clip](../../experiments/margin-count/results.txt)
· [Replay](../../experiments/margin-count/README.md)

**Five of eight counting errors disappeared when we used the known
half-second margins.** This is an advantage of the supplied excerpts.
Can it survive on continuous audio where the boundaries are unknown?

[WhAM clips](../../SOURCES.md#s07-wham-clips) from one tag on 2 March
2015 have two simultaneous channels. [#748](caller-audio.md) identified
a correspondence with coda annotations. [#1011](../../experiments/s07-join-audit/README.md)
found that the 48 kHz and 44.1 kHz stereo clips it tested did not match
their paired codas. Our subset comes from the 120 kHz stereo block
where the audit found support for the pairing. We ask how many apparent
extra clicks we can remove by using the known crop margins in this subset.
An annotation-linked sample may favor well-centered calls.

## A paired comparison on identical peaks

On each channel separately, rank 0.2 ms sums of squared first differences.
Take the strongest remaining center and suppress all centers within
15 ms, stopping below 1% of the largest energy. H keeps every peak.
F then removes centers less than 498 ms from either file edge, leaving
2 ms tolerance around each expected boundary. F gets information about
the target duration from the file length. There is no second peak search.

Score one clip only when both channels recover the target count.
For the stricter score, also require every peak relative to the first
to agree with the corresponding S01 time within 2 ms on each channel.
This checks timing against an indexed series. Multiple annotations
could have similar rhythms. No claim of unique identity follows.

| Rule | Count | Count and timing |
| --- | ---: | ---: |
| H, whole file | 12/20 | 12/20 |
| F, use margins | 17/20 | 17/20 |

The [index](../../experiments/recipient/wham.csv) had 47 rows. Requiring
a timing anchor, five or more clicks, matching onset, no pilot group or
overlap with 1258 and greedily retaining disjoint spans and groups left
30. Ten earlier cases listed in the plan were excluded. All 20 remaining
clips were scored. No tuning. A separate sliding-sum implementation
rechecked all 40 channels. The two channels share a clock and the clips
share a deployment. There is no independent date for uncertainty across
encounters. Dropping any one clip leaves four or five net gains.

Clips 1267, 1271, 1337, 1343 and 1416 improved. None worsened.
In 1270 the detector returned eight peaks against five expected, and
six after trimming. Both 1344 and 1415 also retained one excess peak.
Ten excerpts contained another marked onset. Four of the five gains
occurred in those ten. An unmarked interval does not establish silence.
These measurements cannot separate echoes, extra callers, noise and
boundary errors. A passing count does not identify a listener or show
that a whale responded. No discovery changes.

Next test on a new dated deployment with continuous coverage. Hide
crop boundaries and event labels during detection. Compare a detector
given just the signal with the same detector given the target interval.
Keep all simultaneous views on one side of the split.

## Post-scoring sensitivity check

In [the review of #1318](https://github.com/DenisSergeevitch/whales2human/pull/1318#pullrequestreview-6460033728),
@DenisSergeevitch independently recounted the same 20 clips at three
additional energy thresholds. The planned comparison above remains at 1%.

| Energy threshold | Whole file | Known margins |
| --- | ---: | ---: |
| 0.5% | 9/20 | 14/20 |
| 2% | 14/20 | 17/20 |
| 5% | 16/20 | 18/20 |

Knowing the margins improved counts at every threshold tested. At stricter
thresholds, the whole-file detector already avoided more counting errors,
so knowing the margins helped less.
