# Plan · Does the ending of a call change when something happens?

Frozen before any figure below was computed. Owner @boris-timofeenko.

**Where this comes from.** In [#1388](https://github.com/DenisSergeevitch/whales2human/pull/1388) the length of the last gap, after removing what the earlier gaps predict, stayed alike in one caller for some seconds and then faded. That could be a state that wanders by itself, or one that follows events. If another whale's call resets it or pulls it, the caller has reacted to what it heard. That is a listener's response inside the caller's own next call.

## Data

- [S19A](../../SOURCES.md#s19a-retagged-deployment): one tag per date, the one with most calls. sw133b, irregular `i` types and the 51 codas credited to two wearers are left out. Local caller labels within a recording.
- [S06](../../SOURCES.md#s06-depth-and-posture) depth of the wearer.
- **Ending:** as in #1388, the last gap after its regression on the mean of the earlier gaps, within tag and type, in units of its spread. **Opening:** the mean of the earlier gaps, standardized the same way.
- Seen so far: likeness of Ending and Opening between calls by time apart and by same or other caller. Nothing about calls in between, about pull, or about movement. All dates are spent.

## Questions

A **pair** is two calls in a row by one caller A in one recording, with starts 2 to 30 s apart. A pair is *broken* if at least one call of another caller starts between them, and *plain* if not. The unit is the date.

- **C1, reset.** The squared change of A's Ending is larger in broken than in plain pairs. Broken pairs are longer apart, so each broken pair is compared with plain pairs of the same tag whose time apart differs by less than a quarter.
- **C2, pull.** In broken pairs A's Ending moves toward that of the last call B in between. Score: mean of (A2 − A1)(B − A1). A1 enters twice, so the comparison replaces B by the Ending of a random call of another caller in the same recording that is at least 30 s away, 2,000 times.
- **C3, own next move.** For the wearer's calls, Ending correlates with the change of its vertical speed, mean over 30 s after the call minus mean over 30 s before. The comparison shifts the calls of a tag by 60 to 600 s.

Each has two-sided p < .0167 by date (three questions). The same three are scored for Opening. Opening is a guard: if it shows the same or more, the ending is nothing special.

**Verdicts.** *Reacts to others:* C1 or C2 passes and Opening does not pass the same test. *Tied to the caller's move:* C3 passes. *Wanders by itself, as far as we can see:* none passes.

## Sensitivity, before the real score

Plant a pull: move A2 of broken pairs a share w of the way to B, with w of 0, .1, .2, .3 and .5, after replacing the order of Endings by a random one that keeps their fade with time (each caller's Endings are shifted against its times). Report the smallest w that C2 finds in 80% of 100 sets. At w = 0 it must pass in at most 5%.

## Amended before any real figure

The planted test of C2 found a pull of one half in only 17% of sets. Seven dates had a call of another caller 30 s away in the same recording, too few for a test by dates.

- C2 now takes the replacement for B from another caller anywhere on the same tag, at the time of B moved by one random offset of 30 to 600 s per tag. This keeps how endings follow each other. Dates are weighted by the square root of their pairs.
- C2 passes with p < .0167 against 2,000 such offsets and the same sign on more than half of the dates. It then speaks about these dates and not about dates in general.

## Stated after a comment

The regression for Ending uses groups of one tag, type and click count with at least 8 calls, as in #1388. This plan had not repeated the number.

## Checks

A second program with its own reader, ranks in place of standardized values and medians by date for C1 and C2.
