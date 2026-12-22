# Plan: do whales shorten their codas when several others are calling?

Owner: @fatalbazuka, with Claude (Anthropic, Opus 5.6) running the bundled
`$autoresearch` loop. Frozen on 2026-12-22 before any outcome below was computed.
**Exploratory**: the recordings are reused, by many contributors and by our own T-473
and T-1164. Seen before freezing: event counts of the sister test on pauses, not of this one.

## Question and closest work

Animals that share a noisy channel often shorten or speed up their calls. A coda of a
given type can be made faster or slower, so a whale could squeeze it when two or more
others are calling.

[T-435](../theories/failed/overlap-tempo.md) looked at codas started inside another
call, T-42 at early endings, and T-34, T-473 and T-1164 at copying one partner's tempo.
We found no test of duration against the number of voices in LOG.md or in the pages of
all 1,263 pull requests.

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

- **Prediction time:** the start of coda b by role B, type T.
- **Outcome y:** minus the log duration of b, so positive means shorter. B must have a
  type-T coda ending in the 30 s before b.
- **Cue:** 1 if two or more other roles ended a coda 0.5 to 20 s before b starts, 0 if
  exactly one did. With none, abstain.
- **Score:** the cue's coefficient in a least-squares fit of y on the cue, the same
  measure of B's previous type-T coda and the mirror, after subtracting the mean of
  each role and type within each stream. Expected sign: positive.
- **Mirror:** the same count from codas that start in the 20 s after b ends.

## Strongest rival

A tempo shared by the group that happens to be fast when many call. The mirror and the
whale's own previous coda address it. Within one stream a role label can still change
animal, which adds noise.

## Decision

The interval is a 95% percentile interval from 4,000 draws of whole dates, seed
20261222. The forecast leaves out one date at a time and averages error over dates.

- **Candidate:** the interval's lower end is above 0, the score exceeds the mirror,
  and the cue lowers forecast error.
- **Retire:** the score is 0 or less.
- **Inconclusive:** anything else, or fewer cases than 100 with and 100 without the cue.

The later dates are reported by the same rule and cannot rescue a development result.

## Sensitivity, listed now, never used to rescue a verdict

Window 10 s and 30 s; own coda within 15 s; type 1+1+3 only; number of voices 0 to 3 in place of the cue; tag wearer only; others only; without sw061b.

## Synthetic check, run before scoring

40 artificial panels each. Tempo and type habits are shared and nobody listens, unless
the effect is planted.

```text
synthetic no effect mean -0.001  sd over panels 0.008
synthetic short     mean +0.043  sd over panels 0.012
```

## Known limits

Missing annotation is not silence. Role labels are local and can change animal. A tag
hearing a coda does not show that another whale heard it. Seven reused dates cannot
confirm anything, and nothing here can show causation or meaning.

```sh
python3 -I experiments/crowd_tempo.py --self-check
python3 -I experiments/crowd_tempo.py "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
```
