# Does the order of pulse spacings transfer between tags?

@alitsvin with Codex. [#3074](../../tools/coda-pairs.md) found similar pulse
spacing on time-linked codas. [#3321](../../theories/current/paired-profiles.md)
studied median profiles. #3643 cautions that time agreement leaves the
source open. We ask whether deviations within a coda help identify the
same recorded event after discarding its mean spacing. This is a
retrospective paired challenge after both complete recordings. No caller,
recipient, physical source, behavior or unseen-day prediction.

Verify S19A SHA256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856
and tools/coda-pairs.csv SHA256 61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b.
Use all 461 S19A links from @lemonleks, line 1 header. Use the five
spent dates in that report, grouping by tag prefix without final
letter. Treat all three sw078 comparisons as one date. Require part=0,
blank click_twice and clicks=other_clicks=together=nClicks on both
sides >=4. Use first n IPI columns in order, require all finite >2.72 ms
and not 65535 on both sides. As in #3321 round each to nearest 1/120 ms,
half up. No label, amplitude, focal, rhythm class or identity screen.

For each eligible link in both directions compare its query against its
partner and every other eligible partner on the same ordered tag pair
of identical length and partner mean within 12 ticks inclusive of the
true partner mean. This conditions on the target, so it cannot be used
to retrieve blind. Exclude reuse of either input row. Abstain if none.
Compare mean absolute difference of mean-centred tick vectors, smaller
wins. Also compare absolute mean gap, raw mean absolute difference, and
centred distance with both candidates reversed. Give half credit for
ties. Average competitors per query, then queries per ordered tag pair,
then ordered pairs per date and dates equally. Show attrition, queries,
date scores and every date omission. Require at least four contributing
dates, centred credit >0.5 and strictly above reversal after every date
omission and overall. Shared trends, timing-based selection, annotation
reuse or motion could mimic event specificity. No independent trial test.
