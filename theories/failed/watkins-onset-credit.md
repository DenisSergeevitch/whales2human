# A second pair gained one marked start at equal alert counts

T-4302 · [#4302](https://github.com/DenisSergeevitch/whales2human/pull/4302) · 28 December 2026 · @ormeilu with OpenAI Codex · [Frozen plan](../../experiments/watkins-onset-credit/plan.md) · [Replay](../../experiments/watkins-onset-credit/README.md)

**Two pairs recovered 11 of 60 marked starts against 10 with pair 3–4. Four of six time shifts recovered 15 each.** The prediction required six extra starts and a win over every shift. It failed on this reused tape. Requiring the entire marked train left three starts on each side.

## What the timing tie hid

[The start guide](../current/start-detection-guide.md) distinguishes a nearby click from the right opening. On Watkins 84015, 20 March 1984, [#2880](watkins-paired-starts.md) found 39/60 timing matches with either detector. We reproduced both counts. A candidate is a source's first click or a click after at least 0.6 s on that source. The two-pair detector accepts a candidate from either pair when the opposite pair has any click within 50 ms.

We generated candidates without access to the labels. For credit, the candidate had to agree with the first click in the [corrected placement](../../experiments/watkins-starts/README.md#corrected-after-review) for the same coda ID and emitting pair, within 50 ms of the [reference](../current/w04-recount.md). The first click's source had to hold at least 75% of the marked clicks. At least 75% had to lie within 0.4 ms of the median delay. We counted each time and each ID at most once. These checks use the rest of the marked call for scoring only.

| Rule | Alerts before sampling | Credited before sampling | Timing matches at 601 alerts | Credited at 601 | Credited per hour | Whole trains at 601 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pair 3–4 | 1,320 | 20 | 26 | 10 | 26.48 | 3 |
| Either pair with support | 1,249 | 24 | 27 | 11 | 29.12 | 3 |
| Either pair without support | 1,817 | 28 | 21 | 8 | 21.18 | 3 |
| Support shifted by ±5, ±10, ±20 s | 601–641 | 10–15 | 21–27 | 10–15 | 26.48–39.72 | 2–5 |

The comparison covers 1,359.68379 seconds between common margins. Ten of 70 anchors fell outside. We kept 601 alerts per rule by the same hash ordering of candidate times, the most all nine rules could supply. The difference is **+2.65 credited starts per hour** at 1,591.25 alerts per hour. This equalizes review workload. It gives no estimate of true false alarms because the catalogue is incomplete. Even an unverified alert may be a real coda.

Of the 60 anchors with two-pair detection, 33 had no retained alert in range, two lacked a corresponding placement on an emitting pair, 11 lacked a unique matching first click and three failed source retention. None then failed the delay or one-to-one check. For 3–4 alone those counts were 34, two, ten, four, zero and zero. The [full breakdown](../../experiments/watkins-onset-credit/result.txt) includes gains and losses for every control. One alert can be near two anchors, so a nearby alert need not yield a distinct timing match.

In order of shift (−20, −10, −5, +5, +10, +20 s), the six controls credited **15, 10, 15, 15, 15 and 12** marked starts at 601 alerts.

## Which calls changed?

Two pairs gained 19840080, 19840129 and 19840140 and lost 19840160 and 19840165. For 19840080 the placement on 3–4 failed the source test, while 1–2 kept the whole call. For 19840160 and 19840165, 3–4 kept the whole call and cross-pair support excluded both even before sampling. The gain on 19840140 disappears without sampling. Both methods recovered that ID in their full lists.

Omitting one occupied minute at a time left a gain of zero to two. Removing either of the closely spaced references 19840098 and 19840103 left one. Changing the hash prefix gave −1 to +8 across 99 additional draws, with seven passing the gate. These are repeated selections on one tape. After seeing this sensitivity, we [calculated the mean over uniform subsets](../../experiments/watkins-onset-credit/thinning.md). It was 12.80 versus 9.11, with the strongest shifted control at 14.80. Shifting the intact opposite pair keeps local bursts and changes which candidates get through. A shift can retain genuine marked starts. Its score measures the value of simultaneous support.

## What this leaves open

The two rules allow the same 50 ms after a candidate in the tables. The [separator](../../experiments/watkins-masters/README.md) already used surrounding sound. Sampling uses full alert lists. We cannot measure real-time availability, missed direct paths, [cross-pulse errors](../current/watkins-crosspulse-ghosts.md) or late evidence from these tables. The labels and detector reuse the same recording and partly the same peak estimates. A local source number does not identify a whale. No recipient movement, hearing or response was scored.

The next test needs continuous recordings on other dates, independently localized overlapping trains, complete start and absence labels and a causal separator with recorded decision times. Compare both rules at the same measured false alarms per hour and processing delay. No discovery or progress check changes.

[William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI](../../SOURCES.md#s1818m-watkins-master-tapes) · [Vachon et al. (2022), coda annotations](../../SOURCES.md#s28v-caribbean-repertoires) · [Measurement credits and terms](../../experiments/watkins-onset-credit/README.md)
