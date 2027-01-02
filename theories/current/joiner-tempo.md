# T-1164 · Does a whale that joins after a pause match the coda it just heard?

[PR #1164](https://github.com/DenisSergeevitch/whales2human/pull/1164) · @fatalbazuka with Claude (Anthropic, Opus 5.6)
· [Plan, frozen before scoring](../../experiments/joiner-tempo-plan.md) · [Replay](../../experiments/README.md#joining-tempo)
· parent [T02](shared-rhythm.md) · **exploratory, reused recordings**

**Inconclusive.** When a whale starts calling after at least 20 s without a
marked coda, its first coda resembles the one another whale just made. But
whales already in the exchange resemble their neighbours almost as strongly. The
difference, which is what copying by a newcomer should produce, was
**+0.042 with a 95% interval of −0.134 to +0.781** on 77 joining and 960
continuing codas. A tempo shared by the whole group remains a sufficient
explanation. Copying is not excluded.

## Why joining whales

[T-34](../failed/rubato-following.md) and
[T-473](https://github.com/DenisSergeevitch/whales2human/pull/473) found no
advantage for a heard coda, but both required the listener to have a recent coda
of its own. They could not see a whale choosing its tempo afresh. This page
tests those excluded cases. **The recordings are the same, so the three results
are not independent.**

## Design

The heard coda is the latest same-type coda by another role that ended 0.5 to
10 s before the target began. Both durations are logged and measured from the
mean of that type on that tag, leaving out one minute on each side. A shared
tempo acts on joining and continuing callers alike, so it predicts equal slopes.
Copying by a caller with no recent tempo of its own predicts a steeper slope
when joining. The primary score is the difference D.

## Result

| [S19A](../../SOURCES.md#s19a-retagged-deployment) dates | Joining | Continuing | Slope joining | Slope continuing | D |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development, 7 (6 with joining codas) | 77 | 960 | +0.561 [+0.370, +1.301] | +0.519 | **+0.042 [−0.134, +0.781]** |
| Later, 7 (5 with joining codas) | 17 | 221 | +0.744 [+0.599, +1.104] | +0.898 | −0.154 [−0.234, +0.153] |

The later set was too small to decide anything under the frozen minimum of 60,
and its direction is opposite. Of the 77 joining codas, 42 come from one date
(sw061b, 2015-03-02).

**The heard coda does carry information.** Held-out error for the joining coda's
log duration fell from 0.05500 to 0.03338 when the heard coda was added to a mean
for its type. That is prediction, not evidence of listening: any shared tempo
would do the same.

### Two checks added after seeing the result

- **Is it only the tempo of that recording?** No. Against the recording's own
  mean from more than a minute earlier, the heard coda still cut error from
  0.06508 to 0.03194 (n = 72, better on all six dates). The shared tempo, if
  that is what it is, is local to the last minute or so.
- **Is the heard coda closer than one made after the whale had joined?** Not
  reliably. Mean distance was 0.130 against 0.149, a difference of +0.019
  [−0.002, +0.026], but the heard coda was the closer one in only **24 of 53**
  cases. A few large differences make the average.

### Listed sensitivity, development

| Variant | Joining | D |
| --- | ---: | ---: |
| Pause 30 s | 63 | +0.013 [−0.180, +0.753] |
| Pause 60 s | 50 | +0.037 [−0.146, +0.834] |
| Heard within 5 s | 60 | +0.132 [−0.100, +0.894] |
| Type 1+1+3 only | 66 | +0.015 [−0.250, +0.697] |
| Tag wearer joins | 18 | −0.188 [−0.364, +0.589] |
| Another whale joins | 59 | +0.124 [−0.147, +0.900] |
| Without sw061b | 35 | +0.263 [−0.073, +0.951] |

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) three of these checks change sign: −0.023 with a pause of 30 s, −0.014 with 60 s, and −0.002 with type 1+1+3 only. All ranges include zero as before. By the rule of the program the first and the last of these checks read "retire" in place of "inconclusive". The main difference is +0.025 in place of +0.042, and the answer stays inconclusive.

Every interval includes zero. Without sw061b the heard coda also stops improving
the forecast (error 0.03781 to 0.05646).

## What this cannot exclude

- **Copying.** In simulations where joining whales take 70% of the heard tempo,
  D averages only +0.093 when the shared tempo drifts strongly. The interval
  here is far wider than that.
- **Unmarked calls.** Missing annotation is not silence. A "joining" whale may
  have been calling already, which pushes D toward zero.
- **Copying by continuing callers** would raise the comparison slope and also
  hide an effect.
- **Role labels** are local and can change animal between files. A tag hearing a
  coda does not show that the joining whale heard it.

## Next decisive test

New continuous recordings with identified callers, where a documented silence
precedes the first coda and at least two other whales are calling at
**different** tempos. Copying predicts the tempo of the whale just heard. A
shared state predicts the average of both.
