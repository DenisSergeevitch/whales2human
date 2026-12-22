# Plan: does the whale that opens an exchange also have the last word?

Owner: @fatalbazuka, with Claude (Anthropic, Opus 5.6) running the bundled
`$autoresearch` loop. Frozen on 2026-12-22 before any outcome below was computed.
**Exploratory**: the recordings are reused, by many contributors and by our own T-473
and T-1164. Seen before freezing: the number of exchanges only (development: 67 with at least four codas).

## Question and closest work

An exchange can end because whoever began it stops, or whoever joined it does. If
starting an exchange marks a caller with more to say, the opener should also make its
final coda more often than its share of the calling predicts. An observer could then
use the first voice to predict whose coda will be the last.

[T-1099](../theories/failed/last-round.md) uses "last round" for the previous cycle of
calls and T-258 asked whether an opening coda draws a reply. We found no test of who
ends an exchange in LOG.md or in the pages of all 1,263 pull requests.

## Source, streams and exclusions

Assayag et al. ([S19A](../SOURCES.md#s19a-retagged-deployment)), pinned checksum:
start times, click gaps, local role `Whale` and `guy_coda_type`. One tag per date.
Development: sw106a, 114b, 119b, 061b, 078a, 085a, 090b. The same rule is then run
once on sw091b, 097a, 100b, 115b, 133b, 134a and 103a. All were used by others.

A stream is one tag and one `REC`; nothing crosses a stream. `sw061b00` is split into
its three S01 sections and sw106a codas from 30,655 s on are dropped, two known data
defects ([T-417](../theories/current/quiet-recruit.md),
[T-298](../theories/failed/other-count.md)). Blank and noise types have no type.
Codas with equal click counts and all gaps within 2 ms are treated as one coda
credited twice and never compared with each other.

## Definitions

- **Exchange:** a run of codas in one stream with no annotated gap over 30 s, at least
  two roles and at least four codas.
- **Outcome:** 1 if the opener's role makes the coda that ends last.
- **Expected value:** the opener's share of codas 2 to n. This is exactly its chance of
  being last if the order after the first coda were rotated at random, so runs and
  alternation inside the exchange are kept.
- **Score:** the mean of outcome minus expected value. Expected sign: positive.
- **Mirror:** the same score for the second voice to enter.
- **Forecast:** the share alone against the share plus the excess seen on other dates.

## Strongest rival

Two whales that simply start and stop independently. The first to start then tends to
be the first to stop. Our simulation without any effect gives a score slightly **below**
0, so the test is conservative.

## Decision

The interval is a 95% percentile interval from 4,000 draws of whole dates, seed
20261222. The forecast leaves out one date at a time and averages error over dates.

- **Candidate:** the interval's lower end is above 0, the score exceeds the mirror,
  and the cue lowers forecast error.
- **Retire:** the score is 0 or less.
- **Inconclusive:** anything else, or fewer cases than 50 exchanges.

The later dates are reported by the same rule and cannot rescue a development result.

## Sensitivity, listed now, never used to rescue a verdict

Silence of 20 s and 60 s; at least six codas; excluding exchanges at the start or end of a file; without sw061b.

## Synthetic check, run before scoring

40 artificial panels each. Tempo and type habits are shared and nobody listens, unless
the effect is planted.

```text
synthetic no effect mean -0.056  sd over panels 0.032
synthetic close     mean +0.215  sd over panels 0.040
```

## Known limits

Missing annotation is not silence. Role labels are local and can change animal. A tag
hearing a coda does not show that another whale heard it. Seven reused dates cannot
confirm anything, and nothing here can show causation or meaning.

```sh
python3 -I experiments/last_word.py --self-check
python3 -I experiments/last_word.py "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
```
