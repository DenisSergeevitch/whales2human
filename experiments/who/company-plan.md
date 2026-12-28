# Plan: does a whale click differently when another whale hunts beside it?

Written on 2026-12-23, 20:18 UTC, before the score. Owner @abarsegov, with a Claude Code agent. Program: [company.py](company.py).

## Why

Everything we asked so far compares two whales. They meet the same food, so a likeness never shows that one matters to the other. Here a whale is compared **with itself**: alone, and with another whale hunting at the same place, within three hours. Large males can be known again by the spacing of the pulses in their clicks ([#2310](https://github.com/DenisSergeevitch/whales2human/pull/2310)), so this can be done without a tag.

If the other whale matters, a hunter might click faster (a race for food), slower (to keep echoes apart), or louder (to be heard over the other). If it does not, nothing changes.

## Measure, with every limit

1. **Whales, pace, spacing:** the published tables. A whale counts if its spacing is clear. The same whale: spacings less than 0.1 ms apart.
2. **In company:** another whale with a pace in the same recording, 15 degrees away or more, both clicking for 60 s or more at the same time.
3. **Alone:** the only whale with a direction in its recording.
4. **Pair:** the same whale in company in one recording and alone in another of the same recorder that began 0.2 to 3 hours before or after.
5. **Change:** in company less alone. **Pace:** logarithm of the middle interval between clicks. **Loudness:** middle level of its clicks over the noise, plus the noise, in dB.
6. **Weights:** every whale in company counts once, as the mean of its pairs. Whole weeks of one recorder are drawn, 4,000 times, numpy's default_rng(0), 95%.

## Rule, for pace and loudness each

- **Changes:** the interval does not contain 0.
- **No change beyond the limit:** it contains 0 and lies within 8% for the pace, 2 dB for the loudness.
- **Open:** everything else. **No verdict:** fewer than 100 whales in company or ten weeks.

**Why these limits?** Off California companies of four or more click every 0.50 s and smaller ones every 0.63 s, 23% apart ([#1979](https://github.com/DenisSergeevitch/whales2human/pull/1979)). A third of that is 8%. 2 dB is half of the usual difference between two recordings of one whale.

## Recordings

Development: 2022 at the entrance of the Gulf of Maine, 125 whales in company: pace -3.0% (-8.4 to +5.0), loudness +0.6 dB (-0.3 to +1.7) ([output](company-development.txt)). Two looser ways of naming company, tried before, gave -1.1 and -1.7%.

**Test:** the entrance from 2023 to 2025, six recorders inside the Gulf, and the three new ones of [again-plan.md](../aeon/again-plan.md), if their spacings can be measured. The paces and spacings of the first eight were used before, for likeness between whales. The change between alone and in company was not looked at in any of them.

**How sure?** With the first eight alone, 195 whales in 47 weeks, and the sign of every week drawn anew so that the answer stays hidden ([output](company-power.txt)): if nothing changes the test says so in 93% of tries for the pace and 77% for the loudness. It finds a change of 8% in 97% and of 2 dB in 90%. In one of ten tries the loudness "changes" though nothing does, more often than it should, so a bare pass there will be read with care.

**We expect** no change beyond the limit, for both.

**Without a vote:** company in the later and in the earlier recording, each recorder.

## What it cannot say

- Alone means that the recorder heard no other. A silent whale, or one too far away for the recorder, may be near.
- A whale may be in company because the food is good. Then a change would come from the food. Three hours make this smaller and do not remove it.
- Large males of one sea only.
