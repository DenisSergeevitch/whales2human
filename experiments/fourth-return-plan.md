# Does the other voice leave room for a longer coda?

@Waland2 with OpenAI Codex · exploratory extension of [W04](../discoveries/fourth-click.md).
I have seen launch counts by day, related PRs and file headers, not the return
scores. Reused encounters. The strongest rival is B's existing rhythm and
local activity. Unlike [#10](https://github.com/DenisSergeevitch/whales2human/pull/10)
and [#200](https://github.com/DenisSergeevitch/whales2human/pull/200), compare
two accelerations after long gaps at one common time relative to click three.

## Freeze before scoring

- Use the seven [S01](../SOURCES.md#s01-dominica-dialogues) development dates
  only (106a, 114b, 119b, 061b, 078a, 085a, 090a). Hold out each whole
  date. Transfer once from all seven to [S04](../SOURCES.md#s04-may-recordings)
  May 20 and 23, 2018 (140b and 143a). Use launch sheets with complete
  binary labels except disputed 140b_27 and 143a_8. Never pool tag views.
  Exclude disputed wearer credits as in [#5](../theories/failed/latest-gap.md#checking-both-tags)
  across all tags before selecting one. This is retrospective quality control.
- A is a local role in one REC or sheet. Use W04 unaltered on original
  marks (no reconstruction). Gaps 1 and 2 ≥220 ms, gap 3 in [15,160) ms.
  Sharp if six times gap 3 is less than the sum of the first two. At A3
  +160 ms the fourth mark is known. Ignore A5 onward. This fixed clock
  avoids adding wait just because A4 is earlier. Round to nearest µs.
- B is the most recently started opposite role within eight seconds by
  that clock. Require one wearer and one non-wearer. Track the exact
  S01 local label, pooled non-wearer on May sheets. Keep the first
  qualifying decision per latest B onset, in time order. No replacement
  for bad follow-up. Target the next annotated start of that B strictly
  after the decision and within eight seconds. Missing or later is
  unscored, never silence. Drop disputed A or latest B or target, and
  other-series collisions within 2 ms of A1–4 or either B onset.
  Do not infer hearing, direct paths, distinct animals or a new response.
- Forecast remaining wait by the median of up to 15 nearest scored **mild**
  openings from other training dates. Require at least five. Use squared
  Euclidean distance on B onset age and previous period (each in seconds,
  period missing or >8 s replaced by 4 s plus a missing flag), age of
  B's last observed click (seconds), B wearer flag, counts of B and
  all other starts in the preceding 8 s and A's first two gaps in units
  of 100 ms. Break ties by date, recording and row. No future history.
  On sharp calls only delay this forecast 100 ms (one short gap as a
  working scale), capped at 8 s. As a diagnostic, count A reaching seven
  by class on these very opportunities, never as an input.
- Primary score on sharp returns is mean absolute error in ms, averaged
  equally across represented dates. Print every case and miss. Require
  ≥20 ms saved on development and transfer, with ≥15 sharp returns on
  ≥3 development dates and ≥1 on each transfer date. A loss or shortfall
  rejects the fixed rule on a sufficiently covered split. Sparse splits
  are inconclusive. Show all date omissions and exact date sign flips
  as a sensitivity measure. Require positive savings after every omission
  and better than 95% of 999 random circular shifts of sharp flags within
  recording and ordered roles (seed 270, ties against), preserving B
  starts, local mix and fixed out-of-date predictions, for a candidate.
  Compare applying the same delay on mild calls. Bound all constant
  delays from 0 to 300 ms with hindsight, without choosing a new rule.
- Check B wearer only, ≥100 ms lead from A4, and whether B had started
  during A's opening. Audit focal status against [S19A](../SOURCES.md#s19a-retagged-deployment)
  by tag, onset and opening gaps. On May check first two clicks of both
  B calls against A with the [#88 waveform screen](third_click_transfer.py).
  No exclusions based on these diagnostics. Recount decisive cases with
  a separate implementation. Report uncertainty and errors even if W04
  itself fails in this subset.

Replay target from the root with the pinned ledger versions, S01 and S04
under their source directories and S19A CSV directly under D.

```sh
python3 -I experiments/fourth_return.py "$D" --details
```

## Diagnostic after development, before May

The first command stopped on Windows CSV decoding. Explicit UTF-8
gave 20 wins in 27 sharp returns, 40.362 ms saved against history but
39.066 ms under shifts (add-one tail .358). The original specificity
requirement failed. The 100 ms rule, data and decision stay fixed.

Is this a weak control, or can it distinguish a forecast on these
very calls? Compare A reaching seven under the identical 999 shifts.
For each recording and ordered role pair the exact expected weight
at every position is its fraction sharp. Use that expectation to
bound the extra saving from the correct pairing over all common delays
in [0,300] ms. Check every hit and cap point, including mild positions.
Repeat without the largest sharp development day in training and
scoring, and show how many sharp opportunities get lost at each step.
These are exploratory checks, with no new cutoff or fitted delay.
Keep May separate.
