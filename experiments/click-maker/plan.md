# Plan: which of two tagged whales made the clicks both tags list?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** The click table S429C lists some runs of clicks on two tags. #1284 and #1328 both ended there: dive starts on close pairs
may be the other whale's clicks, and the table does not say whose they are.

**Cue.** When a shared stretch ends, the whale that made it should go on clicking at the same pace. The other list breaks off:
its next click is another train. So compare the gap just outside the stretch with the median of three gaps just inside it, at both edges.
An edge names a whale if its gap departs by less than .1 (log ratio) and the other list's by more than .2. A stretch is named if its edges do not disagree.

**Shared stretch.** Runs of four successive gaps equal to 2 ms on both lists, all above .2 s and within 3 s on the pair's clock,
chained while under 60 s apart and under 20 ms of change in delay. At least 12 clicks.

**Independent check.** Sound reaches the maker's own tag first. The seven close Caribbean and Azores pairs cannot show it, because the delay is
smaller than the error of their clocks. On sw19_241a/b, Norway, the delays reach over a second. The cue uses gaps and never the delay.

**Score.** Share of named stretches where the named whale's tag heard the clicks first. The clock comes from depth tables (4230 s, #505), and
its remaining error and drift are unknown. So take the best share over every clock within 1 s and 50 ppm of it, and give chance the same freedom:
swap the names at random, together for all stretches less than ten minutes apart, 9,999 times.

**Rule.** "The cue names the maker" if p ≤ .05 and the share is at least 80%. Otherwise "not shown".

**Power**, from the delays alone: a cue right 80%, 90% and 100% of the time passes in 72%, 100% and 100% of 200 made-up pairs. A coin passes in 0%.

**Seen before writing this.** The edges on the seven close pairs, which set .1 and .2. For 241, the delays, depths and number of stretches the cue decides
(45 of 50), but not what it says or how it agrees with the delays.

**Limits known now.** One pair, one date. It checks the cue where whales are far apart and applies it where they are close.
A third whale's clicks would be named wrongly. No click times will be published, because the source is link only.
