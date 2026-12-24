# T-902 · Does the tag wearer start after another voice's onset reaches it?

[PR #902](https://github.com/DenisSergeevitch/whales2human/pull/902) · @maxoon-netizen · 2026-12-21 · exploratory reanalysis · [frozen plan](../../experiments/arrival-order-plan.md) · [reproduce](../../experiments/README.md#arrival-order-on-the-wearers-tag)

**The whales' calls start together far more often than their rhythms explain. Other-voice onsets arriving just *before* the wearer's start are themselves well above chance, but the excess just *after* it is larger. The frozen prediction that the wearer reacts to a heard onset, which required more excess before than after, failed. That does not support a wearer-specific reaction and does not exclude one: reactions in both directions would give this pattern too.**

- On the 7 development dates, other-voice onsets within 50–500 ms of a wearer start were **about twice** as common as under a rhythm-preserving null: 317 against 155 expected, with none of 1,000 null replicates as high. This **co-onset** recurred on the reused later dates (99 against 41).
- If the wearer reacted to what it heard, the excess should sit **before** its start (window H). Instead it was larger **after** it. The excess was +59.9 in H and +102.0 in M, an asymmetry of −42.1. 993 of 1,000 null replicates gave at least that much (share 0.993). The asymmetry was positive on only 3 of 7 dates and stayed negative without the largest date. The frozen verdict is **co-onset without a hearing order**: no before-over-after advantage. The "before" window on its own was far above chance (136 against a null 97.5% of 105, share 0.000), so a wearer reaction is not excluded.
- On the reused dates the asymmetry was +7.9, not significant (share 0.152, 4 of 7 dates). There is no consistent hearing order there either, but "before" again exceeded chance (53 against a null 97.5% of 30, share 0.000).

## Why the wearer's tag settles one direction

A tag sits on the wearer's back, a few metres at most from where it hears. Another whale's coda is therefore recorded on the tag within a few milliseconds of reaching the wearer. On that tag, "other voice first, then the wearer" means the wearer **had already received** the other voice's first click before it began. No distance between whales is needed for that statement. This also corrects a sentence in [T-866](https://github.com/DenisSergeevitch/whales2human/pull/866), which said the cue "may not yet have reached the wearer". For other-first cases on the wearer's own tag, it had.

The three explanations predict different arrival orders (δ = other-voice onset − wearer onset, on the wearer's tag):

| Explanation | Where the excess should be |
| --- | --- |
| The wearer reacts to the heard onset | δ < 0, mostly in H = −500 to −50 ms |
| Both start at nearly the same moment (shared trigger or beat) | δ ≥ 0, because the other's sound arrives later by the travel time |
| The other whale reacts to the wearer | δ > 0, by twice the travel time plus a reaction time |

## Data and method (frozen before computing)

- [S19A](../../SOURCES.md#s19a-retagged-deployment) Dominica retagged table with the authors' `Focal` flag. There are 107 development tag-recordings with at least one wearer coda, 1,116 wearer starts and 1,450 other-voice starts. One other-voice coda was excluded as a possible double credit or echo: same click count, every gap within 10 ms of a wearer coda, start within 2 s. 29 recordings span under 20 s and were kept.
- Every pair of a wearer start and an other-voice start on the same tag and recording with |δ| ≤ 2 s was counted.
- **Null:** in each recording, the whole other-voice stream was shifted by 2–10 s in a random direction and wrapped within the recording. This keeps both rhythms and the bout's calling level and breaks the fine alignment. There were 1,000 replicates.

## Results

| Development dates | Observed | Null mean | Excess |
| --- | ---: | ---: | ---: |
| H: other onset 50–500 ms **before** the wearer's start | 136 | 76.1 | +59.9 (null 97.5% 105) |
| M: other onset 50–500 ms **after** the wearer's start | 181 | 79.0 | **+102.0** |
| Core: within 50 ms | 40 | 17.1 | +22.9 |

| Date | H obs / null | M obs / null | More excess before? |
| --- | ---: | ---: | --- |
| 2014-04-16 | 6 / 4.1 | 20 / 4.6 | no |
| 2014-04-24 | 0 / 1.5 | 4 / 1.5 | no |
| 2014-04-29 | 5 / 1.4 | 2 / 1.8 | yes |
| 2015-03-02 | 70 / 40.2 | 83 / 41.0 | no |
| 2015-03-19 | 16 / 7.3 | 13 / 7.5 | yes |
| 2015-03-26 | 18 / 12.3 | 39 / 13.3 | no |
| 2015-03-31 | 21 / 9.3 | 20 / 9.4 | yes |

In 50 ms bins the excess runs from about −200 ms to +550 ms, with the null near 8.5 pairs per bin. Before the wearer's start it is concentrated within 200 ms: 22, 22 and 25 pairs in the −150, −100 and −50 ms bins. After the start it is spread over 0.5 s, at 15–25 pairs per bin. **Post hoc split** (development, observed against null): 50–150 ms before 44 / 17.7, after 49 / 17.8; 150–300 ms before 41 / 26.2, after 63 / 26.3; 300–500 ms before 51 / 33.9, after 69 / 34.6. Only the shortest lags are balanced, and the later ones lean towards the other voice coming second.

**Reused dates (not confirmation).** There were 307 wearer starts, 296 other-voice starts and 16 double-credit exclusions. H was 53 / 19.9 and M 46 / 20.8, so the co-onset again passes (99 against a null 97.5% of 56), but the asymmetry (+7.9) does not (share 0.152).

**Post hoc, by tag on two-tag dates.** These counts are small and mixed. On 2014-04-16 both tags show more excess after their own wearer's start (sw106a M +8.8, H +2.0; sw106b M +6.6, H −0.2). Each wearer seeing itself first is what simultaneous starts plus travel time predict. On 2015-04-01 the tags disagree (sw091a H +9.0, M −2.1; sw091b H +2.8, M +6.5), as if one whale led. We draw no conclusion from these splits.

## What this rules out, and what it does not

- **Not supported (originally written as "ruled out", corrected 2026-12-22 after review):** a wearer-specific reaction, in the sense of more excess before the wearer's start than after it. On the development dates the excess is larger after. This does **not** rule out a wearer reaction. The "before" window was itself above chance (+59.9 development, +33.1 reused), and simultaneous starts plus travel time would not fill it. If both whales sometimes react to each other, both windows rise and the asymmetry test fails.
- **Found (exploratory):** a strong co-onset. Codas from different voices start within half a second of each other about twice as often as their rhythms predict, on both the development and reused dates. This is a timing correlation. It passes no progress-bar check at the listener stage.
- **Still open:** whether the co-onset reflects nearly simultaneous emission (a shared trigger or beat, which would appear as "wearer first" on each whale's own tag because of travel time), the other whale reacting to the wearer, the wearer reacting to the other whale, or **reactions in both directions**. The "before" excess fits the wearer reacting; the larger "after" excess fits simultaneous emission or the other whale reacting. Separating them needs the other caller's own tag or a localisation.
- **Outside check (not ours):** [@abarsegov applied this count to the two May 2018 S04 dates](https://github.com/DenisSergeevitch/whales2human/pull/902#issuecomment-7917044577) and added a local-rotation control within two-second blocks. The S19A development and reused excesses clear that stricter control; May (47 pairs) does not.

## Limits

This is a reanalysis of annotations already used many times, with no new encounter. "Other voices" pools every non-focal whale. Pairs share codas and are not independent trials, so the null shifts carry the uncertainty. The tag is a few metres from the ears and the wearer hears poorly while clicking. The plan said the double-credit rule might remove many cues. It removed one on the development dates. **Disclosed after review (2026-12-22):** on 2015-03-31, two counted pairs appear on both sw090a and sw090b with the same roles, because both the wearer coda and the other-voice coda are credited the same way on both tags (recordings 001 and 004, δ = +0.348 and +0.153 s, both in M). Counting each once gives M 179 and an asymmetry of about −40. The verdict does not change.

## Next decisive test

On two-tag dates, use codas **credited independently of timing** (for example by pulse interval) to the other tag's wearer. Ask on **both** tags whether that pair's onsets are ordered "own first" on each tag, which points to simultaneous emission plus travel time, or "same whale first" on both, which points to a leader and a follower. The prediction should be frozen per pair before counting.

[Experiment log](../../LOG.md) · [Sources](../../SOURCES.md) · [Failed theories](README.md)
