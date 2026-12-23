# Plan · Does the table miss a call while the wearer itself is calling?

Frozen before any listed or missing call was compared with the wearer's own calls. Owner @boris-timofeenko.

**Idea.** Whales seem to hold back while another one calls and just after ([T-465](../../theories/current/own-cycle.md)). All such work counts the calls that a table lists. The wearer's own clicks are by far the loudest on its tag. If they cover the calls of others, the table would show fewer overlaps than there were, and turn-taking would look stronger than it is. Two tags on one date can tell: the second tag lists the calls of its own wearer whatever the first one hears.

**Seen already.** For [T-1487](https://github.com/DenisSergeevitch/whales2human/pull/1487) the same pairs were scored by depth. Under water about 95% of calls are listed on both tags. The number of overlapping calls was counted for this plan (30 of 191), and not whether they are listed.

## Data and rule

[S19A](../../SOURCES.md#s19a-retagged-deployment) without sw133b and [S06](../../SOURCES.md#s06-depth-and-posture), ordered pairs of tags A and B of one date with five copies or more on one clock (078a and 078c, 090, 091, 119).

- **Calls:** codas credited to the wearer of B on tag B, with tag A between 2 and 200 m. Codas credited to both wearers are left out.
- **Listed on A:** A has a coda with the same number of clicks within 1 s of the expected time that is not credited to A's own wearer. Second reading: any coda not credited to A within 1 s.
- **Covered:** the call overlaps a coda of A's wearer. **Just after:** it starts within 2 s after such a coda and does not overlap one. **Free:** all others.
- **C1.** Listed share of covered calls is lower than of free calls. Fisher test by date, combined over dates (exact, one-sided p < .05), on the first reading.
- **C2.** The same for calls just after.
- **Missing overlaps matter:** the difference of C1 is 20 points or more. **Overlaps are listed well:** the 95% interval of the difference excludes 20 points. Otherwise undecided.
- All other calls listed on B, not credited to either wearer, are a second set without a verdict. A wrong count of clicks in a copy of A's own call could look like a missing overlap there.

## Check

A second program: clock from the median of copies in quarters of the record, and gaps compared by the first and last click times.
