# Follow-up after scoring · 2 January 2027

The [main result](results.txt) failed the deletion rule. Two seven-tick
runs on 31 March have the same flags and outcomes, 090a 2922–2928 and
090b 2778–2784. These were noticed after scoring. [T-1621](../../theories/current/asleep.md)
also describes shared movement that day. I saw the first and last
[S3092L](../../SOURCES.md#s3092l-cross-tag-links) offsets near −1450 s
in [@lemonleks's table](../../tools/coda-pairs.md), plus the pair counts.
This diagnostic asks whether **one common period** could account for the
gain. No new prediction or claim that both tags recorded identical calls.

Check the merged table at the [parent digest](../rise-clock/repo.sha256)
(61ef5989…45c8b), not the provisional version. For every pair of mixed
runs on different tags of one date, use all S19A links for that tag pair
(including partial), reversing sign if reversed. Use suffix swDDDx.
Shift the first run by the minimum and maximum other_tag_later_s,
respectively. Require positive overlap of the two spans from ten seconds
before first tick through 30 s after last at both extremes. These are
empirical offsets, not guaranteed error bounds. Report missing links.
For each overlapping pair independently subtract its two contributions
to R−A with fixed weights and also remove both entire runs from the
main schedule, recomputing weights on remaining tags and dates. Keep
original boundaries, probabilities and controls. Show single-run removals
too. No exclusions in the original result. No inferred biological timing,
new source assignment or use of aligned flags in prediction.
