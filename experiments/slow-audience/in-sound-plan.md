# Plan: did a crowd hide slow clicks from the test of T-2122?

Written on 2026-12-25, after the scores of [T-2122](../../discoveries/slow-click-audience.md) and before any number below was computed. Owner @abarsegov, with a Claude Code agent.

## Why

T-2122 says "no audience effect": the odds of slow clicks change by x1.02 (0.87 to 1.21) for each other whale, and the rule asks for an upper end below 1.25. We had checked that a crowd does not hide slow clicks ([`plant`](audience.py)), but put the rows into the click tables, after detection. The review of @DenisSergeevitch on [#2859](https://github.com/DenisSergeevitch/whales2human/pull/2859#pullrequestreview-6508112794) showed that such a trial says nothing about detection. Inside the Gulf of Maine the same trial done in the sound finds 58% of the rows of a whale with no other near and 42% with three or more near.

If each other whale hides 4% of the slow clicks here, the upper end passes 1.25 and the verdict falls.

## What is done

[`in_sound.py`](in_sound.py) adds real slow clicks to the sound of every recording of the published sets: 704 sets of 2022 to 2025, 1,905 recordings, each case and its controls one or two hours away.

1. **Wave forms:** 61 loud slow clicks of these recorders, 45 ms on either side of the top, without the sea below 1 kHz.
2. **Rows:** clicks, gap, scatter, elevation and loudness of a real row, drawn at random. Loudness is in dB above the usual noise of the *day*, so a recording that whales make noisy hides more.
3. **Direction:** that of the caller of the set, in all its recordings. Six rows for each recording, one after another. All recordings of a set get the same rows, so they differ in the sea only.
4. **Then the published programs:** detector, directions, search for rows. The real slow clicks of the caller are left out. A row is found if five of its clicks or more are heard and the search returns a row there.

## Rule

f = change of the share of rows found for each other whale, others counted as in T-2122 (more than 90 degrees from the caller, inside a set). Real rows are those that were found, so each added row counts by 1 / (share found at its loudness with one whale or none), 10 at most.

Published odds divided by f, both in the same 2,000 draws of weeks, for the test seasons 2023 and 2024 to 2025 together. The limits are those of the [first plan](audience-plan.md).

| Verdict | When |
| --- | --- |
| **No audience effect, as published** | upper end below 1.25 and lower end 1 or less |
| **The crowd hid an audience effect** | lower end above 1 |
| **Undecided, the published verdict falls** | otherwise |

Without a vote: 2022, each test season, all three together, and the share found by the number of whales in the recording. The last one also tells how much of the flat 11% in the figure is made by the loss.

## Seen before

The published odds and the trial inside the Gulf. Of this trial only four recordings, to see that the program runs.

**We expect** a loss of 1 to 4% for each whale, so either of the first and the third verdict can come.

## Outcome, 25 December 2026

Scored once. **No audience effect, as published.** Published x1.02 (0.87 to 1.21), share of added rows found x1.02 (0.99 to 1.06), corrected for it **x1.00 (0.86 to 1.18)**, 421 sets of the test seasons ([output](in-sound.txt)). Without a vote: 2022 x0.87 (0.66 to 1.12), 2023 x0.89 (0.75 to 1.07), 2024 to 2025 x1.18 (0.87 to 1.56), all three x0.95 (0.83 to 1.09). Found with 0, 1, 2, 3, 4, 5 and six or more hunting whales: 58.5, 60.4, 60.7, 58.4, 55.7, 57.6 and 52.5%.

**No loss was seen for the whales that the test counts, and we had the sign wrong.** They are more than 90 degrees from the caller. For each further one the detector found 2% more of the added rows in the test seasons and 5% more in 2022, not fewer, where we had expected a loss of 1 to 4%. Dividing by that factor is right, so the scores stay. @DenisSergeevitch [noticed it](https://github.com/DenisSergeevitch/whales2human/pull/3019#pullrequestreview-6509350043), and in an unplanned look of their own found that whales nearer than 90 degrees do hide rows: x0.96 (0.92 to 1.00) for each in the test seasons. The fall to 53% with six or more whales compares unlike recordings and counts all hunting whales, near ones too. It is a separate result.

## Not covered

- Whales that are not counted because their usual clicks are hidden.
- Chance rows, up to a quarter of all ([T-2038](../../discoveries/slow-click-listeners.md)). The loss acts on them too.
