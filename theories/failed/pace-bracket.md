# T-1542 · Can an intervening opening pick between two recent paces?

@loglapa with OpenAI Codex · [#1542](https://github.com/DenisSergeevitch/whales2human/pull/1542) · [Plan](../../experiments/pace-bracket-plan.md) at 11d573627fb2ff9822a235a26d305d022c522d43 · [Replay](../../experiments/README.md#pace-bracket)

**Retire this rule.** Repeating the last focal opening gap cost 35.98 ms mean absolute error. Using the intervening opening to choose a point between the last two focal gaps cost 46.11 ms. This tests a continuous alternative to [type copying](wearer-heard-type.md) and [count copying](heard-count.md) on reused recordings.

At the next focal B start X, take the midpoint of B's last two first intervals. Move halfway from there toward whichever of those two is nearer the latest intervening nonfocal A first interval. Keep the midpoint on ties. This allows A to select a pace even when its own gap is outside B's recent range. Persistence and shared bout tempo could do as well. A already lay nearer the latest B gap in 99/173 cases, so this cue can reflect a change underway before X.

## What counted

Codex reconstructed openings from the Dominica Sperm Whale Project recordings as tabulated by Assayag, Gero, Paradise and Diamant (2026), [S19A](../../SOURCES.md#s19a-retagged-deployment). Exploratory only. All dates including S01, S06 and possible shared or repeated animals stay in one spent pool. No fitting, new encounters or independent biological sample. The replay lists all 23 views with first and last annotated starts, roles and selection. Dates complete after normalizing March and May. The plan's tag exclusions and first remaining tag per day remove 988 of 3,933 rows. Of 1,153 focal starts, 272 lack two prior starts within 30 s in the same REC, 452 have gaps less than 10 ms apart, 161 lack an intervening A and 95 fail the 300 ms lead at A click two. All 94 shorter-side and 79 longer-side forecasts have a second mark within one second. Cases reuse history. No silence inferred.

Mean absolute errors in ms, averaged first within date, then equally across dates.

| Date | Tag | Starts scored | Midpoint | Latest | With A |
| --- | --- | ---: | ---: | ---: | ---: |
| 2015-04-01 | sw091a | 6 | 34.35 | 9.61 | 45.93 |
| 2015-03-02 | sw061b | 88 | 55.08 | 51.10 | 51.43 |
| 2015-04-07 | sw097a | 3 | 19.51 | 11.81 | 25.52 |
| 2015-04-10 | sw100a | 2 | 9.14 | 8.84 | 5.10 |
| 2016-04-12 | sw103a | 2 | 34.08 | 14.77 | 39.24 |
| 2016-05-12 | sw133a | 1 | 8.55 | 14.13 | 11.34 |
| 2016-05-13 | sw134a | 2 | 19.56 | 13.24 | 16.40 |
| 2014-04-16 | sw106a | 4 | 117.30 | 102.76 | 133.15 |
| 2015-03-19 | sw078a | 16 | 28.36 | 24.99 | 30.49 |
| 2014-04-24 | sw114b | 4 | 3.25 | 6.87 | 2.83 |
| 2016-04-24 | sw115b | 1 | 17.56 | 24.73 | 21.14 |
| 2015-03-26 | sw085a | 27 | 15.23 | 13.18 | 15.48 |
| 2014-04-29 | sw119a | 2 | 272.85 | 180.92 | 226.88 |
| 2015-03-31 | sw090a | 15 | 20.50 | 26.74 | 20.64 |

A beat midpoint on 98 starts and latest on 89, but large misses mattered. On sw119a (CSV lines 3514 → 3515), A reduced midpoint error from 184.67 to 96.09 ms while latest missed by only 7.51 ms. Removing this two-case date flips the overall 0.69 ms midpoint gain to a 2.79 ms loss. Leave-one-date gains range from −2.79 to +1.97 against midpoint and −11.38 to −7.38 against latest, including removal of the 88-start day. Neither clears the planned 1 ms threshold. Date shuffles averaged 45.34 ms and 1,414/2,000 matched or beat A. Shuffling retains date distributions but breaks local tempo. With a 600 ms lead, 146 starts on 13 dates give 51.75 midpoint, 40.01 latest and 50.92 with A. The additional exclusions were 11 shorter and 16 longer.

## Could perfect direction choices have saved the rule?

**Post hoc diagnostic.** Give the rule the answer and let it choose whichever of its two forecasts is closer to the observed gap. No cue fell exactly on the midpoint. Even with hindsight the error is 36.17 ms, just above 35.98 for repeating the latest gap. The stricter guard gives 40.26 versus 40.01. So on these cases the fixed step alone makes the required gain impossible. This failure cannot tell us whether the other opening carries useful information for a different forecast.

Related tests asked about [which gap opened a call](https://github.com/DenisSergeevitch/whales2human/pull/1161), [change size](https://github.com/DenisSergeevitch/whales2human/pull/1270) and [tempo drift](https://github.com/DenisSergeevitch/whales2human/pull/950). Here the two most recent focal gaps define both choices and the intervening opening selects one. Treat overlapping dates as reuse.

## What could reverse the order?

TsTo plus ICI1 gives the second mark on one recorder, rounded to microseconds for arithmetic. No cross-clock alignment. Precision, sampling and filter delays, drift, direct versus reflected peaks, clipping and masking are unverified. A missed earlier X or differential path or marking error of at least the printed margin could erase the apparent lead. Both guards assume the recorded marks. No bounded travel time to a listener, attachment, movement, distinct sources or real-time role attribution established. Focal is a retrospective stream label. Even disputed wearer credits remain anonymous, including sw091a. No cases qualify for identified listener inference. Removing future rows and hiding unfinished gaps changed zero decisions given labels.

The independent decimal replay initially exposed tied starts. Sorting A before simultaneous X incorrectly displaced an earlier eligible A (172 cases). Reading B before A at ties and requiring A strictly after the previous B restores 173, with all means within 0.001 ms of rounded arithmetic. For tied A starts the larger gap sorts last. Post hoc, omitting all three REC groups containing four tied timestamps leaves 113 starts on 14 dates, errors 47.49, 36.34 and 47.30 ms respectively. No threshold changed.

A new test needs independently localized callers on fresh dates, continuous coverage and pre-call movement. Compare against persistence within matched activity and tempo before claiming a listener effect.
