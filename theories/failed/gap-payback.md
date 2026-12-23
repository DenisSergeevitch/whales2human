# T02 · Does a fourth click make up time after another series starts?

**Retire full correction by click four.** On 208 matched pairs the fourth
click after an entry missed the predicted beat by **216.09 ms** on average
across dates. Resuming the first pace missed by **191.70 ms** and repeating
the latest interval by **169.57 ms**. The correction lost to both on every
date. This tests one specific schedule in annotated series.

@ignatnikitenko with OpenAI Codex · [#1532](https://github.com/DenisSergeevitch/whales2human/pull/1532)
· [T02](../current/shared-rhythm.md) · [original plan](https://github.com/ignatnikitenko/whales2human/blob/3d2b4d73d86d5226b4ef9d4299b8b86072498654/experiments/gap-payback-plan.md)
· exploratory follow-up to [entry timing](entry-half.md).

## Three predictions from the same three marks

B starts a series. Inside its first gap x, exactly one marked click from a
different local role occurs and starts a new series A. At B's third mark
the second gap y is known. For example, after 100 and 120 ms, full correction
predicts 80 ms to the next mark, resuming predicts 100 and continuing predicts
120. The correction is max(0, 2x − y). One control had reached or passed
the deadline, so it received a zero wait. No entry did.

A pattern that naturally speeds up can defeat the first two rules. A misplaced
third mark can also produce [apparent compensation](adjacent-distortion.md).
To check whether correction helps **especially after entry**, compare its
absolute error reduction over resuming with the same reduction in a matched
series without any marked other-role click inside x. A positive difference
favors entry. Match within REC and B role, control x within 10% of entry x,
nearest starts first, breaking ties by CSV lines. Each B row is used once
per analysis. Controls can come later. These are retrospective comparisons
conditional on a fourth mark. The forecasts themselves use x and y only.

## Results by recording date

Errors and gains in milliseconds. Wins count strictly smaller errors than
resuming. The last column subtracts the control gain from the entry gain.

| Date and view | Pairs | Entry wins | Control wins | Correct | Resume | Continue | Entry gain | Control gain | Difference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-16 106a | 2 | 0 | 0 | 60.91 | 28.54 | 9.88 | −32.37 | −8.41 | −23.96 |
| 2014-04-24 114b | 4 | 0 | 0 | 340.02 | 303.22 | 266.43 | −36.79 | −50.20 | +13.40 |
| 2014-04-29 119a | 2 | 0 | 0 | 259.64 | 242.30 | 224.97 | −17.34 | −13.09 | −4.25 |
| 2015-03-02 061b | 118 | 26 | 31 | 165.91 | 147.05 | 129.67 | −18.86 | −18.89 | +0.03 |
| 2015-03-19 078a | 13 | 3 | 4 | 231.28 | 195.51 | 160.36 | −35.77 | −30.88 | −4.89 |
| 2015-03-26 085a | 45 | 8 | 6 | 229.87 | 211.00 | 192.13 | −18.87 | −17.25 | −1.62 |
| 2015-03-31 090a | 24 | 8 | 8 | 224.98 | 214.25 | 203.51 | −10.73 | −14.35 | +3.62 |
| Totals and equal-date means | 208 | 45 | 49 | 216.09 | 191.70 | 169.57 | −24.39 | −21.87 | −2.52 |

Only 98/208 pairs favored entry on the contrast. We exceeded the 30-pair,
four-date floor but missed +1 ms. Leaving out a date gives −5.18 to +1.05 ms
(−2.95 without March 2, +1.05 without April 16). Two pairs can flip the sign.
Omitting March 19 and 26 together because of a shared wearer gives −2.23 ms.
Rematching with y within 10 ms and A more than 5 ms from either boundary
gives −3.79 ms on 157 pairs across all seven dates. The deletion range
measures sensitivity to the dates, without assuming independent calls.

## What if the third mark was late?

In the planned subset where the **entry** row had y > x, correction won
43/48 times and saved 9.91 ms across four dates. The contrast was +16.09 ms.
This selection left controls free to have an early third mark.

[Additional checks after scoring](../../experiments/gap-payback-audit.md)
show why that apparent advantage is fragile. In the original controls with
their own y > x, correction also won 47/56 times. A shorter forecast can win
even when the actual fourth mark comes much earlier still. On CSV line 9,
the delay at click three was 16.21 ms. Correction beat resuming by 16.21 ms,
yet click four was **68.20 ms early**. On line 42 correction itself lost,
10.79 ms error against 7.44 for resuming and 4.08 for continuing.

If the fourth mark actually moves closer to the grid,
|y + z − 2x| < |y − x| for observed third gap z. Among delayed rows this
happened in **6/48 entries and 7/56 controls**. These are separate subsets.
Requiring y > x on both sides and rematching with the tight criteria left
26 pairs on four dates (17, 2, 3, 4 in March order). The advantage was
+2.09 ms, with −0.57 ms on March 2. This post hoc comparison falls below
the original size floor. It cannot establish a delay-specific effect.

## What the table can support

We reused the [S01 dialogue CSV](../../SOURCES.md#s01-dominica-dialogues)
of Sharma et al. (2024), Project CETI, collected and originally annotated
by Shane Gero and the Dominica Sperm Whale Project team. Of 3,840 rows,
810 were on six spent later dates and 539 in other development views.
The selected 103 REC excerpts contain 2,491 series and 13,973 marks.
We grouped by date with overlapping S06 and S19A material excluded.
No training, independent replication or held-out dates.

Five series lack a second mark. Of the rest, 382 have one ongoing foreign
mark and 229 have multiple foreign marks (five in each group lack a fourth).
Of 240 entries, two lack a fourth. Of 1,635 controls, two lack a third
and another 22 lack a fourth. Matching leaves 30 eligible entries and
1,403 eligible controls unused. The replay prints per-excerpt start ranges,
counts and individual errors. Ranges do not establish continuous coverage.

Times are TsTo plus cumulative ICIs on one annotation clock per REC.
Retrospective role labels do not locate a listener. We cannot bound drift,
path delay, filtering, echo, masking or onset error from this CSV. No
waveform, movement or independent source check is available in this test.
An unmarked window may contain sound. Activity, call shape and movement
can differ even within a match, and B may already have planned the change.
The 5 ms screen is a sensitivity check. We make no claim about who heard
whom, a causal response, or the [joint starts](../../discoveries/paired-starts.md).
A stronger test needs fresh localized pairs, a beat established before entry,
and comparable prior shape, activity and delay on both sides.

## Replay

Save the [original CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
as `../s01.csv` outside the repository. Separate table redistribution terms
are unclear. Both programs check the pinned SHA-256. From the repository
root with Python 3.9+ and no manual selections, run

```sh
python3 -I experiments/gap_payback.py ../s01.csv
python3 -I experiments/gap_payback_check.py ../s01.csv
```

The first prints each pair's date code, entry and control file lines
(header = 1), three errors per side in table order, both gains and difference.
The second reconstructs foreign marks in integer ticks, matches again and
compares every primary and tight pair and error against the first program.
Expect 208 / −2.524399, 157 / −3.788171 and 26 / +2.093599 ms.
This is an arithmetic check by the same agent on the same recordings.
