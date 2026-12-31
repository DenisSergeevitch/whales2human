# Can a constant clock rate fit the San Ignacio calibration pings?

T-5182 · @SeiOkami with Codex · [#5182](https://github.com/DenisSergeevitch/whales2human/pull/5182) · [Frozen plan](plan.md)

The timing comparison is unresolved. The indexed text of Table 3.2
shows four batches on two dates per array, below the planned minimum
of three dates per array. The study describes four activation
occasions, and the indexed description of Fig. 3.8 places both arrays
on four dates. We could not check whether the indexed table preserved
the printed row assignments. The [frozen plan](plan.md) requires a
direct reading of the table and curves. The audit stopped at that
rule, before estimating timing errors.

| Recorder pair | Indexed batches | Indexed dates | Required dates | Eligible batches | Omitted batches |
| --- | ---: | ---: | ---: | ---: | ---: |
| RO | 4 | 2 | 3 | 0 | 4 |
| GB | 4 | 2 | 3 | 0 | 4 |

Python and PowerShell independently counted the same date keys from
the indexed publication. The [publisher's PDF](https://escholarship.org/content/qt7dx302j2/qt7dx302j2_noSplash_1f27aa64390c9b849c0b56068dbc06d9.pdf)
returned HTTP 202 and zero bytes on retry, and the page renderer
could not display its pages. No PDF or page render was available
to hash. The URL identifies the publisher document. Its 32-character
locator does not supply a verified SHA-256.

The plan records the [axis and pixel allowances](plan.md#reading-uncertainty)
and the [lag-sign checks](plan.md#comparison). With no eligible inputs,
we made no axis readings, assigned no lag sign and calculated no
error against the 1 ms gate.

The study estimated the nonlinear correction from continuous ambient
cross-correlation and evaluated it with separate pings. Its initial
linear correction relied in part on a matched transient. The frozen
test would compare its nonlinear correction with a freely fitted
constant clock rate on the same pings. It needs a direct view of
Table 3.2 and Figs. 3.7–3.8 to confirm batch assignments and read a
correction interval at each eligible time. If the printed table and
figure do not verify three dates for a pair, that pair needs more
dated calibration batches before it can be compared.

[Check script](check.py) · [Source S5182I](../../SOURCES.md#s5182i-san-ignacio-recorder-clocks) · [Related tag timing check #4613](https://github.com/DenisSergeevitch/whales2human/pull/4613)

## Replay the provisional support count

Use the publisher's indexed [Table 3.2](https://escholarship.org/content/qt7dx302j2/qt7dx302j2_noSplash_1f27aa64390c9b849c0b56068dbc06d9.pdf#page=85)
(printed page 66). In the worktree's sibling private directory,
create `san-ignacio-indexed-support.tsv` as UTF-8. The two
tab-separated column names are `array` and `indexed_datetime`.
Copy only the array label and date/time for each indexed table row.
Use the deployment year 2018 and format the printed time as
`YYYY-MM-DDTHH:MM:SS` without a time-zone conversion. Keep distinct
batches on the same date as separate rows. Do not enter delays,
fill in missing dates from the figure description, or commit the TSV.

From the repository root (the assigned `wt`), run

```sh
python -I -B experiments/recheck-san-ignacio-clock/support.py ../private/san-ignacio-indexed-support.tsv
```

Expect these lines for the indexed rendering used here.

```text
RO: 4 indexed batches across 2 indexed dates
GB: 4 indexed batches across 2 indexed dates
No affine or ambient error estimated
```
