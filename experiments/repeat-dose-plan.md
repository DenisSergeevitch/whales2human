# Plan: does hearing a rhythm twice in a row win a whale over more often?

Owner: @fatalbazuka, with Claude (Anthropic, Opus 5.6) running the bundled
`$autoresearch` loop. Frozen on 2026-12-22 before any outcome below was computed.
**Exploratory**: the recordings are reused, by many contributors and by our own T-473
and T-1164. Seen before freezing: event counts only (development: 467 conflicts after a repeated type and 223 after a changed type, under a slightly looser rule).

## Question and closest work

One heard coda does not make the listener's next coda match its type
([T-135](../theories/failed/type-switch.md), and open pull requests #252, #268 and
#317). Perhaps one is not enough. If whales are won over by insistence, a type heard
twice in a row from the same whale should be adopted more often than a type that
whale has only just switched to.

We found no test of the number of repetitions heard in LOG.md or in the pages of all
1,263 pull requests. Closed draft #266 asked something else: whether a repeater makes
the other whale keep the other whale's **own** type.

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

- **Prediction time:** the start of coda b by role B.
- **Conflict:** the latest coda by another role A, ending 0.5 to 15 s before b, has a
  different type from B's own latest coda, which ended within 30 s. Other cases abstain.
- **Outcome:** 1 if b has A's type, else 0.
- **Cue:** 1 if A's previous typed coda, ending within 15 s before its latest, had the
  same type; 0 if it had a different one. With no earlier coda by A, abstain.
- **Score:** the cue's coefficient in a least-squares fit of the outcome on the cue, the
  share of A's type and the share of B's own type on that tag, both counted more than
  60 s from b. Expected sign: positive. Those shares use later codas, so this is a
  retrospective contrast.
- **Mirror:** the same rule with A's next two codas after b, starting within 15 s. A
  common habit makes b resemble a coming run as much as a past one.

## Strongest rival

Habit. Types repeated by A tend to be the types everyone is using at that moment, so B
would produce them anyway. The two shares remove part of this and the mirror the rest.
The mirror is conservative, since A may also copy B.

## Decision

The interval is a 95% percentile interval from 4,000 draws of whole dates, seed
20261222. The forecast leaves out one date at a time and averages error over dates.

- **Candidate:** the interval's lower end is above 0, the score exceeds the mirror,
  and the cue lowers forecast error.
- **Retire:** the score is 0 or less.
- **Inconclusive:** anything else, or fewer cases than 60 repeated and 60 changed.

The later dates are reported by the same rule and cannot rescue a development result.

## Sensitivity, listed now, never used to rescue a verdict

Heard within 8 s; own coda within 15 s; heard type 1+1+3 only; tag wearer only; others only; without sw061b.

## Synthetic check, run before scoring

40 artificial panels each. Tempo and type habits are shared and nobody listens, unless
the effect is planted.

```text
synthetic no effect mean -0.001  sd over panels 0.035
synthetic dose      mean +0.156  sd over panels 0.042
```

## Known limits

Missing annotation is not silence. Role labels are local and can change animal. A tag
hearing a coda does not show that another whale heard it. Seven reused dates cannot
confirm anything, and nothing here can show causation or meaning.

```sh
python3 -I experiments/repeat_dose.py --self-check
python3 -I experiments/repeat_dose.py "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
```
