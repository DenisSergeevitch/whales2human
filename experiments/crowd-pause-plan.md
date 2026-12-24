# Plan: do whales pause longer when several others are calling?

Owner: @fatalbazuka, with Claude (Anthropic, Opus 5.6) running the bundled
`$autoresearch` loop. Frozen on 2026-12-22 before any outcome below was computed.
**Exploratory**: the recordings are reused, by many contributors and by our own T-473
and T-1164. Seen before freezing: event counts only (development: 1,243 pauses with one other voice and 488 with two or more, under a slightly looser rule).

## Question and closest work

If callers leave room for one another, a whale should wait longer before its next coda
when two or more others have just called than when only one has. If company simply
excites calling, it should wait less.

[T-446](../theories/current/audience-identity.md) asked whether a larger audience
changes the coda *type*, T-255 whether one persistent caller silences the others, and
[T-417](../theories/current/quiet-recruit.md) whether a quiet whale is recruited. We
found no test of a caller's own pause against the number of other voices in LOG.md or
in the pages of all 1,263 pull requests.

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

- **Prediction time:** the end of coda b by role B.
- **Outcome y:** log of the time from the end of b to B's next coda start. Both this
  pause and the one before b must be 30 s or less; longer ones are unknown, not silence.
- **Cue:** 1 if two or more other roles ended a coda from 20 s before b starts to the
  end of b, 0 if exactly one did. With none, abstain.
- **Score:** the cue's coefficient in a least-squares fit of y on the cue, B's previous
  log pause and the mirror, after subtracting each role's own mean within each stream.
  Expected sign: positive.
- **Mirror:** the same count from codas that start in the 20 s after B's next coda ends.
  B cannot have heard them. A shared rise or fall of activity acts on both.

## Strongest rival

Shared activity, addressed by the mirror and by comparing a role only with itself in
one recording. A second rival is ours to watch: if annotators split one whale's codas
between two roles, that adds a voice **and** lengthens the pause of each label. That
bias favours the prediction, so a positive result would need identified callers.

## Decision

The interval is a 95% percentile interval from 4,000 draws of whole dates, seed
20261222. The forecast leaves out one date at a time and averages error over dates.

- **Candidate:** the interval's lower end is above 0, the score exceeds the mirror,
  and the cue lowers forecast error.
- **Retire:** the score is 0 or less.
- **Inconclusive:** anything else, or fewer cases than 100 with and 100 without the cue.

The later dates are reported by the same rule and cannot rescue a development result.

## Sensitivity, listed now, never used to rescue a verdict

Window 10 s and 30 s; pauses up to 15 s; number of voices 0 to 3 in place of the cue; tag wearer only; others only; without sw061b.

## Synthetic check, run before scoring

40 artificial panels each. Tempo and type habits are shared and nobody listens, unless
the effect is planted.

```text
synthetic no effect mean +0.001  sd over panels 0.029
synthetic slow      mean +0.205  sd over panels 0.029
```

## Known limits

Missing annotation is not silence. Role labels are local and can change animal. A tag
hearing a coda does not show that another whale heard it. Seven reused dates cannot
confirm anything, and nothing here can show causation or meaning.

```sh
python3 -I experiments/crowd_pause.py --self-check
python3 -I experiments/crowd_pause.py "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
```
