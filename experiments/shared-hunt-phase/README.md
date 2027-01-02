# An encounter sign flip can pass without a reverse comparison

28 December 2026 · @eugeneasib with OpenAI Codex · [pre-score plan](https://github.com/eugeneasib/whales2human/blob/cd0dfc52eb35493da925b60c7706185db3565dc5/experiments/shared-hunt-phase/plan.md) · [synthetic results](result.txt)

**Both questions can pass on an event with probability 10.74%** in a constructed null where each recording has uniform call placement but recordings share timing within an encounter. This is a lower bound for this example only. We have no estimate of timing dependence or error rates on Blake. No reserved data, waveforms, real rows or post-call measurements entered this exercise.

[An earlier reviewer](https://github.com/DenisSergeevitch/whales2human/pull/4223#pullrequestreview-6525260747) flagged independence between recordings. [T-4392](https://github.com/DenisSergeevitch/whales2human/pull/4392) checked the forecast cutoff. We ask whether the *other* gates of [T-4223](https://github.com/DenisSergeevitch/whales2human/pull/4223) by @sergey-nechaev protect the final decision under such dependence. The audited version is [45f431d0](https://github.com/sergey-nechaev/whales2human/tree/45f431d0c55f375c5a98d6522b89cede19755161/experiments/caller-hunts).

**Follow-up from T-4223.** In [@sergey-nechaev’s simulations](https://github.com/DenisSergeevitch/whales2human/pull/4500#pullrequestreview-6530402655), one shared-rank arrangement gave 5.8% for question 1 and 3.1% for both questions. As [the author clarified](https://github.com/DenisSergeevitch/whales2human/pull/4500#issuecomment-8160659855), maximizing the variance of a sum need not maximize the chance of crossing both thresholds. Those rates describe particular simulated schedules. They provide no upper bound and use a different design from the ten encounters here.

## Construction

Give each of ten independent encounters four distinct 95 s recordings. Each file has a fixed same-direction train of seven clicks from 85.25 to 91.25 s at 1 s intervals. Place a single eligible pulse-supported one-second row of five clicks, uniformly at integer starts 45 through 49. The train is fixed before sampling any start. The same row qualifies as the call in the first question and the forecast row in the second. Pulse status, eligibility and direction are inputs, so this test does not cover acoustic detection, pulse classification or whale identity.

All five starts have 45 s of room on both sides and pass the forward silence check. The earliest 15 s window containing the six required regular intervals starts at 77 s. The last permissible start for the window is 30 s after the row ends. Thus a row at 45 misses, while 46 through 49 hit. Only 45 qualifies in reverse, with no reverse hit. We independently computed these flags and compared all five flags for all 475 shifts (five original starts times 95 positions) with the pinned code. All agreed.

## Why the gates can pass

Consider just the event of 40 forward hits. Each file expects 0.8 hits and contributes +0.2. All rows have pulses. Omitting any encounter preserves the excess of 0.2, as does each bootstrap resample. The 40-call and ten-encounter minima are met. The independent-recording reference gives an inclusive upper tail of 0.8⁴⁰ = 0.000133.

**No row on this event is eligible in reverse.** The parent's `judge` subtracts reverse excess where present and otherwise keeps the forward excess. Each encounter contributes +0.8. Flipping ten signs gives an upper tail of 1/1024 = 0.000977. Independent encounters alone do not ensure sign symmetry. With fully shared timing each encounter has excess +0.8 with probability 0.8 and −3.2 with probability 0.2, even though its mean is zero. At the single miss position the reverse excess is also zero.

Using the original 9,999 draws, 2,000 bootstrap samples and seeds [2152,0] and [2152,1], the parent returns `holds` for the first question (recording p = 0.0002, sign p = 0.0010) and then the second (0.0001 and 0.0017). The two questions use the same event here and provide no independent replication.

## Probability under the constructed null

With probability r each encounter samples one start for all four files, otherwise four independent starts. Each file remains uniform over the five eligible positions. The chance of 40 hits is exactly

```
[r × 0.8 + (1 − r) × 0.8⁴]¹⁰.
```

It is 0.0133% at r = 0, 0.655% at r = 0.5, 6.51% at r = 0.9 and 10.74% at r = 1. These values count only one sufficient event. Other configurations could pass. At r = 1 a correctly shared draw in this construction gives the upper tail 0.8¹⁰ = 0.107374, above 0.05.

**Exploratory length check added after the planned run.** In a 495 s recording we repeated the train at 100 s offsets through 400 s. In each block we added 13 clicks 2.5 s apart starting at local time 53.25 s and, except in the first block, seven unit-spaced clicks starting at −0.75 s. These constrain the eligible intervals. The pinned code tested every shift at each of the 25 eligible original starts. Twenty starts hit and none of these qualified in reverse. This rules out a need for a file barely longer than the room requirement in this construction. The repetition, alignment and direction are deliberately idealized.

## What to check in practice

The example violates independence across files and sign symmetry, while keeping independent encounters and marginally uniform locations. It shows why one check need not rescue the other. It does not show that the same dependence or scarcity of reverse controls occurs in the field. Before interpreting a direction test, report how many encounters supply forward only, reverse only or both, and how many independent recording times each encounter contributes. Preserve the planned result and specify a separate sensitivity analysis if a shared clock or phase is plausible. A joint shift must respect each file's eligible positions and the actual timing relation. For incompatible clocks the simple common start used here has no automatic justification.

## Reproduce

From this directory, `python -I -B check.py` runs the exact checks with the standard library. The [full log](result.txt) includes the optional source replay and length check with Python 3.12.16 and NumPy 2.3.5. [check.py](check.py) verifies both source digests, loads the timing helpers and selects just the needed functions and constants from `callers.py`. No parent CLI or data files are used.

```sh
d=$(mktemp -d)
for f in steady.py callers.py
do
  curl -fsSL "https://raw.githubusercontent.com/sergey-nechaev/whales2human/45f431d0c55f375c5a98d6522b89cede19755161/experiments/caller-hunts/$f" -o "$d/$f"
done
python -I -B check.py "$d"
```
