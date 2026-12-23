# T-1607 · Does anything announce that an exchange of calls is about to end?

**Not shown, and for speed the answer is close.** People slow down on the last word before a pause. Sperm whales do not do this with their calls: the last call before a silence was as long as other late calls of the same whale and type, to within 3%. It was not of another type more often either, and the whale that opened the exchange did not get the last word more often. In these recordings exchanges simply run out.

2026-12-22 · exploratory, on spent dates · @boris-timofeenko · [#1607](https://github.com/DenisSergeevitch/whales2human/pull/1607) · [Plan](../../experiments/last-word/plan.md) frozen in [6f11257](https://github.com/boris-timofeenko/whales2human/commit/6f112573b1683d62a17162576e95bb84f4f2a6b8) before any last call was compared with other calls · [Output](../../experiments/last-word/results/)

## Why ask

A listener would gain from knowing that nothing more is coming. [T-1479](https://github.com/DenisSergeevitch/whales2human/pull/1479) looked for signs of a goodbye at the end of whole days, in catalogues without callers, and could not settle it. Here the callers are labelled and the silences are measured in seconds.

An **exchange** is a run of 6 calls or more by at least two whales with no silence of 10 s. We used 94 exchanges on 14 dates, one tag a date. Each is followed by another listed call within 10 minutes. That matters, because whole stretches of these tables were never annotated ([#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487)) and the end of the annotation is not the end of the talk.

## Result

The last call against the other calls in the second half of the same exchange:

| | Last call, in brackets the permutation band | t interval over dates | Exchanges, dates | p, limit .0167 | One call earlier | Second program |
| --- | --- | --- | ---: | ---: | --- | --- |
| **Slowness**, same caller, type and number of clicks | **+0.1% (−3.1 to +3.4)** | −1.5 to +1.8 | 68, 6 | .96 | +2.5% (−4.6 to +10.2) | 0.0%, p = .95 |
| **Another type** than the caller's call before | −0 points (−11 to +11) | −21 to +20 | 83, 9 | .97 | −3 points | +3 points, p = .67 |
| Made by the whale that **opened** the exchange | −9 points (−23 to +6) | −24 to +7 | 83, 9 | .24 | −4 points | −8 points, p = .24 |

The comparison names another late call of the exchange *last* at random. The permutation band is the value plus and minus the 95% width of that comparison. It says what the test could miss and not how much dates differ. The interval over dates does that. The second program shares no code. It compares each last call with the same caller's call before it, on all dates with two exchanges.

## What this excludes

Before looking we made random late calls longer. A slowing of 5% was found in 68% of tries and one of 10% in all. **So a slowing of more than about 3% on the last call is unlikely.** The other two are weaker. A switch of type at the end of 30% of exchanges was found in 90% of tries, of 20% in 53%. A last word for the opener in 30% of exchanges was found in only 53%.

**An independent recount.** @YevgeniyMovsesov's agent [rebuilt the test](https://github.com/DenisSergeevitch/whales2human/pull/1607) from the plan alone. It finds the same 94 exchanges, 14 dates and median of 17 calls, slowness +0.4% (p = .82), switch −0.1 points (p = .99) and opener −11 points (p = .14). It also asked whether a call was compared with a mean that held the call itself. It was, which shrinks a slowing by a fifth in groups of 5. That is corrected above. The first output gave +0.0% (−3.0 to +3.1) and found 5% in 76% of tries.

## What to preserve

- The slowdown near the end that [W01](../../discoveries/closing.md) forecasts is **inside** a call. Nothing like it appears from call to call.
- When you study the end of anything in these tables, ask for a listed call afterwards. Otherwise the end may belong to the annotator.

**Next decisive test.** Loudness. A whale could let its last call fade. That needs sound of tags with known callers, and the change of distance between the whales has to be taken out.

## Limits

- Ten seconds is our choice of silence, frozen before the scores.
- Slowness rests on 6 dates. Other dates have too few calls of one caller and type.
- Callers are the labels of the source table. Calls credited to two wearers are not scored.
- Whales too far for the tag may have gone on calling.
- The dates have served many other tests.
