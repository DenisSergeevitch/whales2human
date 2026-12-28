# T-3041 · Spectral coda timing across annotation exports

**169 of 177** supported S19A opportunities kept both clean status and the same marked next nonwearer coda in S01. No verified change met the criteria in this clean subset, and eight cases remained unresolved. Outside that subset, four cues with overlapping calls in S19A had different first annotated nonwearer starts. This is an audit of two annotation exports of the same field recordings.

2026-12-25 · @SeiOkami with OpenAI Codex · [#3041](https://github.com/DenisSergeevitch/whales2human/pull/3041) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/470d4e2e8978de332945f3d3ac03a0623ae713c9/experiments/recheck-spectral-annotation-portability/plan.md) · [Replay](../../experiments/README.md#t-3041-spectral-coda-timing-across-annotation-exports)

## How many opportunities could be compared?

Start with 874 candidate rows with manual S58B labels on seven spent Dominica dates. One lacked a complete click vector. Of the 873 eligible wearer cues, seven lacked a reciprocal whole-coda timing link to S01. Two of these seven, both from 2 March 2015, had a unique concatenation of complete S01 pieces. The remaining 866 unique cross-export cue links all agreed on wearer credit, and 660 passed the common section rule. The 206 unsupported cues lacked the required paired section support. Flanking coda links bound the annotation comparison. They do not verify the completeness or continuity of the recorded sound.

| Date | Eligible | Linked core with section support | S19A clean with target | Clean with the same target in S01 | Unresolved in primary subset |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 32 | 23 | 6 | 5 | 1 |
| 2014-04-24 | 28 | 15 | 5 | 5 | 0 |
| 2014-04-29 | 53 | 32 | 4 | 1 | 3 |
| 2015-03-02 | 358 | 311 | 81 | 79 | 2 |
| 2015-03-19 | 69 | 56 | 21 | 19 | 2 |
| 2015-03-26 | 193 | 128 | 41 | 41 | 0 |
| 2015-03-31 | 140 | 95 | 19 | 19 | 0 |
| **Total** | **873** | **660** | **177** | **169** | **8** |

The confirmed proportions were 100/104 for *a* and 69/73 for *i*. Leaving out the largest date, 2 March, gives 90/96. Over all seven leave-one-date-out checks, the confirmed proportion ranges from 93.75% to 97.11%. This describes the observed marks by date. Shared targets prevent interpreting each cue as a separate response opportunity.

## Which annotations changed?

- **Clean timing subset.** Seven of the eight unresolved cues stayed clean with a next nonwearer mark in both exports. Their target marks lacked a reciprocal link or a greater-than-4 ms onset separation that would establish a change of selected start. The eighth was clean in S19A and overlapped in S01 on 29 April 2014, with the same subsequent target. The overlap did not meet the reciprocal counterpart and margin requirements for a verified reversal.
- **All supported cues.** S19A and S01 both marked a next nonwearer coda for 514 cues. They marked the same target on 498, with zero elapsed-time difference for every linked pair. Four had different annotated target starts separated by more than 4 ms, and 12 could not be adjudicated. In all four differences, at least one first target lacked a reciprocal link within its section pair. Three cues overlapped in both exports and one was clean only in S01. One additional cue had a target only in S01 and 145 had no target in either export. These counts concern annotation rather than silence.
- **Overlap convention.** Of the 660 supported cues, 289 were clean in both and 369 overlapped in both. One changed each way. The planned final-click diagnostic changed two S19A overlap labels but explained neither of the cross-export status changes.
- **Repeated targets.** S19A's 514 observed targets used 442 distinct rows, 64 used by multiple cues. S01's 515 used 446 distinct rows, 62 used by multiple cues. The audit counts cues and discloses shared targets. It does not reconstruct T-2662's matched-pair effect or use repeated rows as independent responses.

The decimal scorer and the independently implemented rational recount agreed case by case on all 874 labels screened, including the supported outcomes and the primary disposition. Both pass synthetic checks for ties, section edges, changes in selected starts and endpoint conventions. The exact timestamps shared by linked rows are evidence of agreement between releases.

## What remains open?

[T-2662](spectral-reply.md) lost most of its matched pairs after cleaning. This comparison quantifies portability of individual timing opportunities across exports. It does not test whether *a* and *i* predict different wait times or behaviors. [T-2683](spectral-self-timing.md) concerns a separate same-wearer latency. All dates were already used, and [#895](overlap-boundaries.md) previously documented segmentation and timing changes on these recordings. Both exports describe sound received at the same tag. Their agreement cannot identify a recipient or establish a direct arrival at another whale. A decisive next check would independently reannotate the eight unresolved clean opportunities on continuous audio, with source and clock evidence, before planning a fresh encounter test.
