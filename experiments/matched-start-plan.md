# Plan: do exchanges that begin with matching codas last longer?

Owner: @fatalbazuka, with Claude (Anthropic, Opus 5.6) running the bundled
`$autoresearch` loop. Frozen on 2026-12-22 before any outcome below was computed.
**Exploratory**: the recordings are reused, by many contributors and by our own T-473
and T-1164. Seen before freezing: the number of exchanges only (development: 32 matched and 36 different starts).

## Question and closest work

When a second whale answers with the same type as the first, perhaps the two are
settling into a duet. The match would then forecast a longer exchange, and it is known
as soon as the second voice has finished its first coda.

[T-131](../theories/failed/matched-reply.md) asked whether the first whale calls again
within 10 s of a match anywhere in an exchange, and T-257 whether it repeats its type.
We found no test of the opening pair against the length of the whole exchange in LOG.md
or in the pages of all 1,263 pull requests.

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

- **Exchange:** a run of codas in one stream with no annotated gap over 30 s and at
  least two roles.
- **Prediction time:** the end of the first coda by the second voice.
- **Outcome y:** log of one plus the number of codas that follow in the exchange.
- **Cue:** 1 if the first codas of the first two voices have the same type, else 0.
- **Score:** the cue's coefficient in a least-squares fit of y on the cue and on whether
  each of the two codas is the common type 1+1+3. Expected sign: positive.
- **Mirror:** the same rule reading each exchange backwards, from the last codas of its
  last two voices. If long exchanges are simply more uniform, both ends show it.

## Strongest rival

Common types and uniform exchanges. The 1+1+3 terms and the mirror address them. A file
can also end before the exchange does, which shortens the outcome in both groups.

## Decision

The interval is a 95% percentile interval from 4,000 draws of whole dates, seed
20261222. The forecast leaves out one date at a time and averages error over dates.

- **Candidate:** the interval's lower end is above 0, the score exceeds the mirror,
  and the cue lowers forecast error.
- **Retire:** the score is 0 or less.
- **Inconclusive:** anything else, or fewer cases than 25 matched and 25 different starts.

The later dates are reported by the same rule and cannot rescue a development result.

## Sensitivity, listed now, never used to rescue a verdict

Silence of 20 s and 60 s; seconds remaining in place of codas; excluding exchanges at the start or end of a file; without sw061b.

## Synthetic check, run before scoring

40 artificial panels each. Tempo and type habits are shared and nobody listens, unless
the effect is planted.

```text
synthetic no effect mean +0.010  sd over panels 0.094
synthetic match     mean +0.591  sd over panels 0.087
```

## Known limits

Missing annotation is not silence. Role labels are local and can change animal. A tag
hearing a coda does not show that another whale heard it. Seven reused dates cannot
confirm anything, and nothing here can show causation or meaning.

```sh
python3 -I experiments/matched_start.py --self-check
python3 -I experiments/matched_start.py "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
```
