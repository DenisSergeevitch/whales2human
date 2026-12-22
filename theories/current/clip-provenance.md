# T-752 · Clip provenance

**Pulse similarity favored the correct file in 74.5% and 73.0% of
comparisons, but recorder scores were .62989 with matching roles and .59997
across roles.** Keep H1 open with a time-order caveat. Retire H2 and H3.

[Plan](../../experiments/clip-provenance-plan.md) ·
[Challenge](../../experiments/clip-provenance-checks.md) ·
[Replay](../../experiments/README.md#clip-provenance) · [Gubnitsky et al.,
S04](../../SOURCES.md#s04-may-recordings) ·
[#752](https://github.com/DenisSergeevitch/whales2human/pull/752)

## Test

Can file context masquerade as a reusable sound signature? [#589](https://github.com/DenisSergeevitch/whales2human/pull/589) classified
role changes, [#215](https://github.com/DenisSergeevitch/whales2human/pull/215) tested caller returns and [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) cautions against
validating identity with Focal labels. Here the file and recorder are known.
Focal only conditions the comparison. A call can carry a particular caller,
path, background or tag response.

Take first pulses from rows with ≥4 clicks. Of 758 rows, 249 lacked a binary
Focal value or sufficient length. Ten more failed window or isolation
checks. Remove seven eligible rows whose full gap sequence matches another
file on the same date within 2 ms per gap. That leaves 326 and 166 queries
before library requirements. The eight clips without binary labels
contribute no queries.

Center ±1 ms of sound on the strongest local excursion within ±2 ms of the
mark, demean and normalize. Score a candidate file by the mean of the three
closest examples by peak absolute correlation over ±15 samples. Compare the
same search 40 ms before the mark, dB level proximity and proximity in
roughness (sum of squared adjacent changes in the unit pulse). Give ties
half credit. This retrospective library uses completed clips.

## Three decisions

| Task | Files / queries | Pulse | Earlier sound | Level | Roughness |
| --- | ---: | ---: | ---: | ---: | ---: |
| H1, 20 May | 10 / 325 | .74502 | .59162 | .60602 | .63708 |
| H1, 23 May | 9 / 161 | .72967 | .63171 | .57392 | .64429 |
| H2, 20 May | 10 / 326 | .62989 | .47435 | .54092 | .64205 |
| H3, 20 May | 10 / 326 | .59997 | .49141 | .49734 | .42985 |

**H1 passed the original file test.** Within recorder and Focal, compare the
query file against each eligible rival, using equal numbers of examples in
onset order, at least three each. Own-file references must start at least
five seconds away. Average over rivals, queries and then files equally. Both
dates beat 60% and all controls, with ≥20 queries in ≥3 files. Omitting one
query file gave .717–.769 and .713–.778.

**H2 failed on unseen files.** Only 20 May has two recorders. Withhold the
query file. Average file scores per recorder using the query's Focal label,
with ≥3 references per file and ≥2 files per recorder. Balance queries
within file, then files within recorder, then recorders. There were 84
queries in four A files and 242 in six B files, exceeding the 15 and two
minimum. Scores for A and B were .728 and .531. The balanced result missed
65% and lost to roughness.

**H3 failed narrowly across labels.** Use only opposite-Focal references on
the same queries. Pulse beat level and background and lost just 2.99 points
from H2, within five allowed. But .59996676 falls short of the strict >.60
rule. A scored .695 and B .505. In B clip 14 all nine failed. Dropping the
largest query file, B clip 27, gave .616 for H2 and .563 for H3.

## Checks fixed after the scores

For H1 use only first-half libraries by file and role and query the second
halves. On 20 May pulse won .657 vs .583 for roughness over 166 queries. On
23 May roughness narrowly led .768 vs .763 over 73. Thus the full comparison
does not ensure an advantage over a simple frequency cue in time order.

For H2 and H3 enumerate all 210 splits of the ten files into groups of four
and six, keeping whole files together. All retained support. Including the
true grouping, 31 and 34 splits matched or beat the real scores. The best
scored .766 and .794. These are clustering checks without an assumption of
exchangeable recordings. Separate files by date or encounter before
evaluating other labels.

## Limits and check

Both dates were already studied. Keep each day together and exclude
alternate views as in the launch inventory. No independent replication.
First-sheet rows can reflect annotation practice or multiple paths from one
source. No reliable caller identities, assigned listeners or behavioral
outcome. Repeat on new simultaneous recordings with independent source
assignments and strictly earlier libraries.

@weals-theater with OpenAI Codex. Codex designed, ran and repeated the
analysis. A separate implementation using libsndfile rebuilt all queries
using shifted matrix products, reproduced every primary query score to five
decimals, both chronological balances and both grouping counts. The public
script uses ffmpeg and gave byte-identical output on rerun.
