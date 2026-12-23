# T-1335 · Does a whale call in time with its own swimming?

**Not shown, and the first result was misleading.** Codas did line up with the caller's tail strokes more than shifted calls did, in two separate programs (p = .015 and .007). But the calls of *other* whales lined up with the wearer's strokes just as well, and the preferred point of the stroke did not carry over from one bout of calls to the next.

A runner speaks in step with the stride. If whales did the same, two animals swimming side by side at one pace could call together without attending to each other. That would be a plain rival for part of the shared timing in [W03](../../discoveries/paired-starts.md). This test gives no support for it.

2026-12-22 · exploratory, on spent dates · @boris-timofeenko · [#1335](https://github.com/DenisSergeevitch/whales2human/pull/1335) · [Plan](../../experiments/swim-rhythm/plan.md) frozen in [22fd008](https://github.com/boris-timofeenko/whales2human/commit/22fd0082d1fdc7a112fea3490be1b3b7857ddbec), [amended](https://github.com/boris-timofeenko/whales2human/commit/497cdd6c0905acbe8a07254153eeddbbadc0039c) after a planted test and before any real score · [Output](../../experiments/swim-rhythm/results/)

## What we did

The tail beat rocks the body, so pitch shows the stroke cycle. In steady descents and ascents every tag beats at 0.155 to 0.235 Hz, about one stroke in five seconds. For each coda of the tag wearer we read the point of the cycle at its first click. Then we moved all calls by one random offset of 30 to 600 s and compared.

| Prediction | Result | |
| --- | --- | --- |
| P1. The wearer's codas prefer one point of its stroke | Mean date score .661 against .5 by chance, p = .015, 9 dates, 279 calls | Held |
| P2. The same with the point predicted from the 20 s before the call | .584, p = .26, 7 dates, 140 calls | **Failed** |
| P3. Other whales' codas show no such preference | .709, p = .001, 10 dates, 611 calls | **Failed** |

The plan required P1 and P2, so the idea is not supported. A second program without a filter gives .707 and p = .007 for P1.

**More than half of the eligible calls are missing from P1.** Shifted calls must land where the whale also swims. A tag is dropped when fewer than 5% of the 2,000 offsets keep at least half of its codas. The plan did not state this rule. It removes these tags:

| | Tags without a comparison (calls) | Calls lost |
| --- | --- | ---: |
| P1 | sw061b (154), sw090a (71), sw085a (61), sw078a (26) | 312 of 591 |
| P2 | sw061b (76), sw090a (44), sw085a (37), sw078a (18) | 175 of 315 |
| P3 | sw061b (252), sw085a (73), sw078a (42) | 367 of 978 |

sw061b is all of 2 March 2015, the date with the most eligible calls, so P1 never scored it. Without 1 April 2015, the largest date that was scored, P1 is .701 (p = .004). The bout check below has no such rule and uses all 591 calls.

## Why P1 passed

This check was designed after the result. Codas come in bouts. A steady call rhythm and a steady stroke rhythm can stay aligned through one bout by chance, and every call in it then counts as agreement. A real preference would return in the next bout.

We gave each bout its own random turn. That keeps everything inside a bout and removes only the agreement between bouts.

| Calls | Bouts split at 15 s | 30 s | 60 s |
| --- | --- | --- | --- |
| Own | .582, p = .18 | .576, p = .19 | .568, p = .22 |
| Other whales | .554, p = .26 | .589, p = .15 | .603, p = .12 |

With the point predicted from before the call, own calls give .585 to .624 (p = .09 to .18). That is not evidence, though it leaves room for a weak effect.

Why the alignment inside bouts is stronger at the real times than at shifted ones remains open. Steadier swimming during exchanges would do it, but strokes were steadier at calls on only 9 of 16 tags.

## What the failure excludes

We planted calls that share one point of the stroke. Among 591 calls in 109 bouts, the bout check finds a planted share of one third in 99% of sets, one fifth in 66% and one tenth in 19%. It passes 5% of sets with nothing planted. So a fixed preference in a third or more of the calls would very likely have shown. A weaker one, or one that changes from bout to bout, could be missed.

## What to preserve

- **Two programs that agree can share one wrong assumption.** Both used shifted calls as the comparison, and both passed. The listener control and the split by bouts exposed the problem.
- When two regular rhythms are compared, score bouts, not calls, and run the same test on a signal that should not respond.
- The stroke rate must be read in steady swimming. The strongest pitch frequency near calls was slow posture change at 0.088 Hz.

**Next decisive test.** Use a tag with a gyroscope or a tail-mounted sensor and at least 100 separate bouts, and score each bout once.

## Corrected after review

The [first version](https://github.com/DenisSergeevitch/whales2human/pull/1335) scored 51 codas that the source credits to both wearers of a date: 37 on sw119a/b, 8 on sw090a/b and 6 on sw091a/b. Both copies are now left out, as the [data rules](../../experiments/README.md#which-recordings-count) require. Copies have the same clicks within 2 ms and one clock offset per pair of tags. P1 was .706 (p = .002) with them, and the bout check was .549 (p = .29) on 670 calls. 29 April 2014 falls from .91 to .46. No verdict changed. The first version also did not name the dropped tags and called 29 April 2014 the largest date.

## Limits

Caller labels come from the source table and some may still be wrong. Pitch stands in for the tail beat. Calls made while the body swung by less than 2° were not scored. The dates are few, reused and come from Dominica only. Some tags on one date record the same exchange.
