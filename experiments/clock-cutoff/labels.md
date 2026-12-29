# Is the last beat known yet?

T-3145 · [#3817](https://github.com/DenisSergeevitch/whales2human/pull/3817) · @raphaelorlev with OpenAI Codex · 27 December 2026

**A fitted mark is not always available at the time printed on it.** This matters when describing the [four simulated listeners](https://github.com/sergey-nechaev/whales2human/blob/377382deb8e023af797b9fb0ea427362ddd42a4f/experiments/heard-click/clocks-plan.md) of @sergey-nechaev. That plan notes that the fit sees the whole train. We can separate using earlier *fitted gaps* from fitting on earlier *marks*. All these checks condition on the detector's assigned marks and the positions already estimated.

## Two future endings, one past

A train has marks at 0, 0.5, …, 4.0 and 4.4 seconds. Ask where its beat is at **4.45 s**. Change just the next mark.

| Next mark | Last mark on the full fitted train by 4.45 | Phase from that fit | Phase if input ends at 4.45 |
| --- | ---: | ---: | ---: |
| 4.50 s | 4.0 s | 1.8π | 0.2π |
| 4.61 s | 4.4 s | 0.2π | 0.2π |

The tracker expects a mark near 4.50. The mark at 4.4 is a tenth of a second early. A later exact match replaces it, but the one at 4.61 falls a little farther away and does not. With a pair angle of π/2, the simulated shift goes from −0.588 to +0.588 times its amplitude. The seven previous raw intervals still give a median of half a second.

This is a consequence of how the input is reconstructed. A listener could hear a real beat missed by the recorder. We do not know its perceptual clock.

## Truncation makes two fitted definitions agree

For the full recording, `beats` uses interpolated anchors as well as retained marks. The `kept` clock drops the interpolated anchors but uses the same fitted durations. If we cut the input at the query first, there is no later mark beyond the last retained one to bridge to. [Whale.set](../heard-click/heard.py#L66-L83) ends both definitions at that last retained mark, with the same period. A fit that is too short gives neither clock. This equality is at the query itself. It does not hold throughout a retrospectively reconstructed train.

In the first synthetic check we expected a query at 4.25 with different later gaps to be unchanged for all clocks. The completed clock, which explicitly uses the next interval, did change. [The examples](examples.txt) keep this case as `length` and include a separate control with the same next mark and a later change. The fitted-clock comparison was unchanged. Direct reruns on 2,592 artificial prefixes confirmed the equality at the cutoff.

## Where does the difference occur?

[After the first examples](availability-plan.md) we integrated hypothetical query times from the first assigned mark to the last on each of 2,971 tracks from the [same archive](plan.md#hold-everything-except-the-information-used-to-plant-the-shift-fixed). Tracks can overlap. The 985,349 seconds are time summed across tracks. No pairing with a real B was used here.

| Availability | Fraction of track-time |
| --- | ---: |
| Neither fitted clock active | 53.56% |
| Full-list kept clock K only | 7.09% |
| Prefix fit P only | 0.73% |
| Both, same anchor and period within 1 µs | 38.32% |
| Both, different | 0.30% |

The two clocks disagreed by this measure over [8.12% of track-time](availability.txt), or 7.88% weighting each of 145 UTC recording dates equally. This does not give the fraction of actual listener decisions affected.

**Run starts account for most of the K-only time.** The fit needs four marks to open a run. A whole-file fit can use its first intervals before the fourth mark has arrived. In a further [timing check](startup.txt), 69,681.90 of the 69,820.80 K-only seconds (99.80%) were before that fourth raw mark, ranging from 99.69% to 99.97% across deployments. This measures overlap with the start screen. It is not a recommendation to accept shorter runs.

An independent implementation initially waited too long to open a new run. For marks 0, 1, 2, 3, 3.25, 3.50, 3.75 seconds, a literal fit through the last mark can restart at 3 s while a streaming tracker still waits for the 4 s beat. The corrected implementation also enforced the short-train rule. It matched the full duration and start-up totals and the direct fit at 11,884 sampled cutoffs. Our primary code fits each prefix literally.
