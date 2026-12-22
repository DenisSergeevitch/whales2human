# Plan: does the pulse-interval listener rule make or hide the two timing effects?

22 December 2026 · @lemonleks with omp · **exploratory**: S19A has been used by many tests, and both parent results on it are known. This plan was pushed before any timing under the rule was computed on S19A.

## Question

[#1056](https://github.com/DenisSergeevitch/whales2human/pull/1056) and [#1068](https://github.com/DenisSergeevitch/whales2human/pull/1068) score remote hydrophone recordings, where nobody knows who is calling. They tell whales apart by the pulse interval of each coda (T-1056's listener rule). They find:
- **a shortage:** fewer listener starts in the 2 s after another whale's coda ends, HR 0.437 (0.230–0.832), or 0.611 with possibly missed codas added;
- **no joining excess:** listener starts in the second after another whale's coda begins, HR 1.114 (0.686–1.764).

On the 2014–2016 tags the wearer is labelled, and clearly different callers give the opposite:
- no shortage: HR 0.946 (0.777–1.152) with codas near the wearer's interval removed ([#465](https://github.com/DenisSergeevitch/whales2human/pull/465));
- a joining excess: HR 2.14 for cues unlike the wearer, or unknown ([#737](https://github.com/DenisSergeevitch/whales2human/pull/737)).

So: run the listener rule on the tags, where the answer is known. Does it return the known answer or the remote pattern?

A listener's own coda can be misread as another whale's. A whale rarely starts again right after its own coda, so such errors would fake a shortage. The rule can also merge two whales into one listener, which could hide joining.

## Data

[S19A](../SOURCES.md#s19a-retagged-deployment), with dates from [S01](../SOURCES.md#s01-dominica-dialogues), read by T-465's loader and checked against its SHA-256 list. The 22 tags with wearer labels are used. sw133b has none. T-465's and T-737's own duplicate rules apply, with flags computed once from the labels, so codas logged on two tags do not count twice.

**Pulse interval of a coda:** the median of its positive `IPI1`–`IPI40` values (65535 means missing), as in T-465. **Agreement:** the share of those values within 0.05 ms of the median. **Reliable:** at least 4 clicks and agreement of at least 0.6. All arithmetic on intervals is exact and all limits are inclusive.

**Role of a coda for a listener with centre c:** *own* if reliable and within 0.05 ms of c; *cue* if reliable and at least 0.10 ms from c; *unknown* otherwise. An unknown coda is not a row. It ends, censored, any listener silence that it starts inside: a silence from E to its stop is cut at the first unknown start s with E < s < stop.

## Rows

| Row | Who is the listener | Own codas | Cues | Other codas |
| --- | --- | --- | --- | --- |
| **A** (anchor) | the wearer | labelled wearer | every other coda | – |
| **A′** (anchor) | the wearer | labelled wearer | T-465: codas within 0.10 ms of its signature removed. T-737: split by its 0.1 ms band | – |
| **B** (truth under the remote cue rule) | the wearer | labelled wearer | non-wearer codas whose role is *cue* | unknown |
| **C** (rule, known centre) | the wearer's centre | role *own*, labels ignored | role *cue*, labels ignored | unknown |
| **D** (rule, blind) | every listener T-1056's rule finds in each activity cluster | role *own* | role *cue* | unknown |

- **B and C:** c is the median interval of the tag's reliable wearer codas. Tags with fewer than 8 are left out.
- **D:** the unit is T-465's activity cluster (rows at most 30 s apart), over all of a tag's rows. Clusters hold a median of 16 codas (maximum 295). The remote recordings hold 13 (208). Inside a cluster, T-1056's rule applies unchanged: reliable intervals split into voices at gaps over 0.04 ms, at least 8 codas per voice, median distance to the centre at most 0.035 ms, no other voice centre within 0.10 ms, and at least 8 reliable codas within 0.05 ms. Each listener is its own stratum.
  - **D-wearer (primary):** listeners for which at least half of the own codas are labelled wearer. Their true answer is known.
  - Reported only: D-pure (at least 90%), D-all, and **B on D's clusters** (row B's roles inside the clusters with a D-wearer listener, one stratum per listener, with that listener's centre). The last one separates the rule's effect from the choice of clusters.

## Models

- **Shortage:** T-465's model unchanged (cue: another coda ended in (t − 2, t]; other and own activity in the last 60 s; λ = 1; risk sets within the stratum at equal time since the own last coda). HR, O, E_own and the date-jackknife 95% interval.
- **Joining:** T-737's joint model unchanged (cue: another coda began in (t − 1, t], beside the end cue and three activity terms). HR of the onset cue, O, E_own and its date-jackknife 95% interval. Its end-cue HR is reported.

## Gate, before scoring

Rows A and A′ must reproduce the published figures, or the run stops as a **failed instrument**:

| Row | Model | O | E_own | HR |
| --- | --- | ---: | ---: | ---: |
| A | T-465 | 135 | 157.54 | 0.781 |
| A′, near removed | T-465 | 110 | 110.97 | 0.946 |
| A | T-737 | 262 | 135.90 | 2.54 |
| A′, unlike or unknown | T-737 | 160 | 90.57 | 2.14 |

The gate also prints role counts by label, listeners, silences and events for B, C and D. It prints no outcome for them.

## Reading rule

**Shortage** (needs row B's HR of at least 0.75; otherwise the tags show no clean "no shortage" and the question is void):
- *The rule can make it:* C or D-wearer has HR ≤ 0.61.
- *The rule does not make it:* C and D-wearer both have HR ≥ 0.75 and a lower limit above 0.437.
- Otherwise *undetermined*.

**Joining** (needs row B's HR of at least 1.50; otherwise void):
- *The rule hides it:* C or D-wearer has HR ≤ 1.30.
- *The rule keeps it:* C and D-wearer both have HR ≥ 1.50 and a lower limit above 1.114.
- Otherwise *undetermined*.

**Evidence floor:** C and D-wearer each need at least 100 events and E_own of at least 15 for the cue in question. Below that, the reading is *evidence gap*.

**Prediction:** the rule does neither. It should shave the HR of both cues a little toward the errors described above.

## What each reading means

- *Can make it:* #1056's 0.44 cannot be read as behaviour.
- *Does not make it:* the listener rule does not explain #1056's mismatch with the tags. Missed codas and real differences between the collections remain.
- *Hides it:* #1068's null says nothing about joining on remote recordings.
- *Keeps it:* the listener rule does not explain #1068's null. Missed overlapping codas and real differences remain.

No reading changes either frozen verdict, and none is a discovery.

## Limits, known now

- S19A's intervals are worksheet values. [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) finds about 22% of them wrong for other whales on sw061b. The remote intervals are measured from audio, so the error rates can differ in either direction.
- A tag hears one loud whale and its companions. A remote hydrophone hears untagged whales at a distance.
- This cannot test missed annotations, the other main explanation on the remote recordings.

## Already seen

- Both parents' results on S19A, #1056's and #1068's results, and @abarsegov's related 2018 checks: the joining excess under #1068's cue screen (HR 1.08 on 6 starts), and mixed listeners in 10 of 12 clips.
- #1056's Addendum H: the rule run blind on 19 clips from 2018 gives a shortage HR of 0.62 on 3 starts, too few to settle this.
- On S19A, identity only and without timing: with known centres, 1,181 own, 87 cue and 138 unknown wearer codas on 19 tags, against 424, 1,159 and 727 for other codas. Blind by cluster: 92 listeners on 20 tags with 1,652 own, 1,612 cue and 692 unknown codas; at least half of the own codas are the wearer's for 51 of them. Blind on whole tags, 170 of 606 cue codas of mostly-wearer listeners are the wearer's own.

## Checks

- An independent recount, written from this plan and the parents' plans without reading the scorer, must match every count and coefficient of rows B, C and D.
- The scorer runs once after the gate is pushed. Any later check is labelled post hoc.

## Changes after freezing, before scoring

- **One anchor, 00:56 UTC.** The gate table quotes HR 2.14 for row A′ of T-737 from its page. Its recorded output says 2.1350 ([README line 4263](https://github.com/Takexito/whales2human/blob/28335894da6c8dbdbe50eab38778edda45f5e80a/experiments/README.md?plain=1#L4263)), which the page rounds to 2.14. The scorer gave 2.134990 with the same O and E_own, so its first gate run failed on the rounding. It now compares with the recorded value. No row, model or reading rule changed.
- **Counts under "Already seen", 00:57 UTC.** They came from a quick look in floating point, which put codas exactly 0.05 or 0.10 ms from a centre on the wrong side. The rule above is exact and inclusive, so the gate's counts differ slightly: for example 1,191 instead of 1,181 own wearer codas in row C, and 94 listeners instead of 92 in D. The gate's counts are the ones that hold.
