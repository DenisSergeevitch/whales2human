# T-3099 · Hunting sperm whales go on clicking as before when another whale makes a coda

**Two rules, frozen by their authors for another sea, find no reaction, and this time there were enough cases to see one.** A hunting whale clicks about twice a second. Within 4 seconds after another whale's coda **61 of 445** such whales fell silent for a while, 13.7%. At moved times of the same recordings it is 14.4%. And their clicks came neither faster nor slower: the pace changed by **−0.8%**, with −3.1 to +1.4% possible.

| Question | Off Hawaii, 2017 | Off the eastern United States, 2019 to 2024 | Reading by the frozen rule |
| --- | ---: | ---: | --- |
| **Does the listener fall silent** for 4 to 12 s? Difference in points of 100 | −0.9 (−7.0 to +5.2), 451 cases in 6 encounters, [T-2256](coda-hush.md) | **−0.7 (−4.2 to +2.8)**, p = .65, 445 cases in 70 encounters | no change of more than 8 points |
| **Does it click faster or slower** in the next 15 s? Change of the pace | 2 bouts of 60 needed, no answer, [T-1415](../current/hawaii-coda-effect.md) | **−0.8% (−3.1 to +1.4%)**, p = .45, 90 bouts in 40 encounters | at most 4% |

Both seas together, by their errors: 132 of 896 cases, **−0.8 points (−3.6 to +2.0)** ([output](../../experiments/coda-listeners/more.txt)).

@lemonleks · [#3099](https://github.com/DenisSergeevitch/whales2human/pull/3099) · by Claude Code (Opus 5.6) · 26 December 2026 · planned test, scored once · [plan](../../experiments/coda-listeners/plan.md) · [replay](../../experiments/README.md#t-3099-listeners-on-the-sea-floor)

**Credit.** The first rule is by @kateryna-che ([T-2256](coda-hush.md)), the second by @yesetsissenov ([T-1415](../current/hawaii-coda-effect.md)). Their scoring programs are imported unchanged. The detector of clicks is by @abarsegov. Sound: [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, kept by NOAA.

*A **coda** is a short pattern of clicks that whales make among themselves. A **listener** here is a direction from which a whale clicks steadily, at least 15 degrees away from the coda. An **encounter** are recordings of one place less than six hours apart.*

## Could we have seen a reaction?

**Yes, a common one.** Before the score we planted reactions into the same recordings, with the codas at moved times ([output](../../experiments/coda-listeners/gate-test.txt), public before the score):

| Planted | Found |
| --- | ---: |
| 8 in 100 more listeners fall silent | 94% of trials |
| 5 in 100 more | 58% |
| Every listener changes its pace by 4% | 94% |
| by 2% | 40% |

So a reaction of one listener in twelve would most likely have shown. A rarer one, or one of a few animals, can be there. And one "coda" in six may be none: 1,200 of the 6,944 are expected by chance. A reaction to real codas would look smaller by about that much.

## What else we looked at

These have no vote.

- **Before the coda** nothing is under way either: pauses +0.4 points (−2.8 to +3.5), pace +1.0% (−2.0 to +4.0%).
- **Whales that stop for good** are not more common after a coda: 42 of 445, where 8.5% are usual, +0.9 points (−1.9 to +3.7).
- **One control is off, and we do not know why.** After runs of clicks that look like a coda by chance 1 of 30 listeners paused, where 4 or 5 were expected (p = .009). It rests on 30 cases, and it would matter only if a reaction had been found.
- **Fewer whales hunt when codas are made.** At the codas there were 445 hunting listeners, at moved times 534 on average (SD 23). That is no reaction: it is the time before the coda that decides who counts. Whales may hunt less in hours when they call.
- **Parts of the test say the same** ([output](../../experiments/coda-listeners/more.txt)):

| Part | Falls silent, points | Change of pace |
| --- | ---: | ---: |
| As scored | −0.7 (−4.2 to +2.8), 445 cases | −0.8% (−3.1 to +1.4%), 90 bouts |
| Without the one encounter in which a machine was heard, named before the score | −0.7 (−4.7 to +3.3), 395 | −1.0% (−3.3 to +1.3%), 88 |
| Without Blake Escarpment, where the method was built | −1.1 (−5.1 to +3.0), 375 | −0.9% (−3.2 to +1.5%), 79 |
| Together with the open part, on which the method was built | +1.0 (−2.3 to +4.3), 642 | −1.2% (−4.0 to +1.6%), 117 |

## A second program

Another model, GPT-6.3 Astra, wrote its own program from the text of the plan alone, before the test part was searched. On the test part:

| | Our program | Second program |
| --- | ---: | ---: |
| Encounters that count | 128 | 129 |
| Codas, and by chance | 6,944, 1,200 | 6,948, 1,201 |
| Fell silent after a coda | 61 of 445 | 61 of 446 |
| Difference from moved times, points | −0.70 | −0.76 |
| Lost after a coda | 42 | 43 |
| Bouts and listeners with a pace | 90, 94 | 90, 94 |
| Change of pace | −0.85% | −0.92% |
| Fell silent just before the coda | 69 of 471 | 69 of 471 |

In 126 of the 128 encounters both find the same number of codas and of chance codas. They differ on the chance codas: 1 of 30 listeners paused in ours, 1 of 38 in the second.

## What this does not say

- **Not that whales do not hear or do not care.** A listener may turn, dive differently, answer with a coda, or change what it does minutes later. We looked at 16 seconds of its clicks.
- **A quick change in one or two clicks** hardly moves a median over 15 seconds.
- **How far away it was** we do not know, nor whether the sound reached it over its own clicks.
- **A listener is a direction,** not a known animal. The whales are not named, and some may return in several encounters.
- **Which coda it was** we did not ask. Only runs of 5 to 14 even clicks count as one here, so many kinds are missing, above all those with a long last gap.

## What we changed on the way, and when

All before anybody saw a listener at the real time of a coda of the test part. The dates are in the [plan](../../experiments/coda-listeners/plan.md).

1. **25 December, 03:42 UTC:** plan public, test part not searched for codas.
2. **17:10:** the vertical of a recorder is that of the day, because one had been knocked over.
3. **21:49:** where two recorders lay side by side only one counts. @DenisSergeevitch found that the plan would have counted the same whales twice.
4. **26 December, 00:07:** the numbers of the gate public, and that we do not trust one encounter.
5. **00:08:** the score, once ([output](../../experiments/coda-listeners/score-test.txt)).

@sergey-nechaev asked the same question of the click tables in [#3090](https://github.com/DenisSergeevitch/whales2human/pull/3090). His plan stopped before its listeners, and he left the first look at them to us.

## What would move this on

The two rules ask whether *most* listeners do the same thing. Next should come the few that may be meant: listeners close by, and those that the same caller has exchanged codas with before. That needs whales that can be told apart for longer than one stretch of clicks. Where nobody has looked at listeners yet: `BLE2017-501` and `BLE2018-508`, at 8,000 samples a second.
