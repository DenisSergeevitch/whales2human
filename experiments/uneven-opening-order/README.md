# Opening-order forecast

[T-1887 follow-up report](../../theories/failed/uneven-opening-order.md) · [Frozen plan](plan.md)

## Post hoc tag-release check

[@egbred's #4389](https://github.com/DenisSergeevitch/whales2human/pull/4389) flagged unreliable caller roles on sw106a starting at 30,625 s. We preserve the original timelines and mask any comparison that uses a role at or after the cutoff. No retained forecast window crosses it. The original score and verdict remain in the report.

| Screen | Parent issued / scored | Primary returns | Actual order MAE | Own order with A magnitude MAE |
| --- | ---: | ---: | ---: | ---: |
| Original | 140 / 90 | 65 | .04691066 | .04396100 |
| Exclude only late role 1 | 137 / 90 | 65 | .04691066 | .04396100 |
| Exclude all late roles | 136 / 89 | 64 | .05245124 | .04950158 |

The all-role screen removes one scored return outside the 31 conflicts. The conflicts retain .04613660 vs .03666681. The parent unsigned benefit remains (.02559432 with A vs .02724519 from B history), and the 75 matched earlier-A comparisons retain the same errors.

Run from the repo root with the checksum-pinned S01 CSV saved outside the worktree.

```sh
python -I -B experiments/uneven-opening-order/tagoff.py D/sperm-whale-dialogues.csv
```
