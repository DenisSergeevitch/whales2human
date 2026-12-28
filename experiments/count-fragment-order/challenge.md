# Can the apparent one-link witness share one master?

28 December 2026 · after the primary screen, before the challenge.
The planned necessary screen found a one-offset candidate for
5560 → 5703 (76, 134, 81 and 121, 113, 127). It puts 134 inside a
span covered by other files. The reverse direction needed at least
two offsets. The one-offset candidate disappeared when omitting
component 64. Preserve that screen.

Challenge the optimistic independence of inequalities in two ways:

1. Under a single unedited mono master, assume distinct connected
   components occupy separate blocks. They cannot interleave. For
   every possible pair of triples in the previous screen impose the
   directed order of the components visited from prior through cue
   to return. Omit self edges. Reject any directed cycle across both
   triples. Repeat the minima with 25 ms and nominal guards. This is
   conditional on the block assumption, which e.g. edits could break.
2. Independently of the block assumption, enumerate **all** one-link
   candidates in the screened panel with the favorable 25 ms guards.
   For an external cue C between P and B in one component, the crop
   origin relative to P's origin must be strictly greater than
   −50 ms and at most B minus P starts minus S01 C duration minus
   200 ms. Test every integer sample in that closed-at-right range
   at 44100 Hz. Use only alignments at which at least one crop from
   P's component covers ≥64 samples of C. Require exact agreement
   across every shared sample (mono S07 a2e5d6d, both sides must be
   unchanged crops). Reject if none fit and every candidate origin
   covered that minimum. Otherwise leave unresolved. Report distinct
   forced insertions, uncovered origins, matches and any one-link
   cases without an insertion. Check byte comparisons by a second
   exact search and positive controls on the original overlaps.
   If a one-link comparison survives, it still lacks a measured
   offset. This is exploratory falsification, no new biological test.
