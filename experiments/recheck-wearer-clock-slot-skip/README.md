# One-beat interruption on a tag wearer's calling clock

**Both matched windows have a first-beat wearer mark.** A post hoc check of S19A found a timely mark in all three windows after another whale's coda and in 28 of 45 controls. The marked skip difference in the sole matched pair is zero. The planned later-bracket rule classified the cue window as unresolved and the control as timely. Zero pairs had verified acoustic coverage or supported the planned simulated deletion. The biological question remains open.

2026-12-26 · @SeiOkami with Codex · exploratory reanalysis · [frozen plan](plan.md) · [prescore clarifications](method.md). The plan was committed before scoring and scoring happened locally before a public draft. [T-929](https://github.com/DenisSergeevitch/whales2human/pull/929) pooled starts after another coda. This comparison looks for the same wearer returning on the second and third beats of its own established clock while the other voice continues.

| Planned bracket-based outcome | After the other coda | Control |
| --- | ---: | ---: |
| Timely wearer start | 2 | 18 |
| Other observed wearer return | 0 | 6 |
| One-beat skip template, with or without an A witness | 0 | 0 |
| Unresolved annotation bracket | 1 | 19 |
| Unresolved without a subsequent wearer mark | 0 | 2 |
| Total | 3 | 45 |

All three cue opportunities and 12 controls came from the linked 31 March and 1 April 2015 group. Removing it leaves zero cue opportunities and 33 controls across eight groups. Those groups contribute 2014-04-16 (2), 2014-04-24 (1), 2015-03-02 (8), 2015-03-19 (3), 2015-03-26 (15), 2015-04-10 (1), 2016-05-12 (1) and 2016-05-13 (2) controls. One roster tag with unknown wearer credit (sw103a) and six bouts with start-time ties were excluded. Of 71 issued candidates, 23 overlapped a retained window. No group bootstrap was warranted. The original 0 to +100 percentage-point range is a bracket-based sensitivity that treats the cue outcome as either possible value and ignores the visible first-beat mark in that window. It applies only to this pair under the planned bracket rule.

## Post hoc first-beat check

For each retained window, check the same tag, recording and bout for a wearer onset (`Focal = Whale = 1`) in the inclusive first-beat interval `[b + 0.75G, b + 1.25G]`. Use the earliest such onset, breaking ties by CSV line. A positive mark counts before checking the later bracket. Windows without a timely mark remain unclassified by this check.

The check found timely marks in 3 of 3 cue windows and 28 of 45 controls, including 1 cue and 10 controls that lacked the planned later bracket. On `sw091b` the matched cue's wearer mark (CSV line 2768) falls 0.952 beats after its anchor (line 2766). The matched control's wearer mark (line 2755) falls 0.880 beats after its anchor (line 2753). Both marks contradict a marked skip, giving a cue-minus-control difference of 0 percentage points in the pair. The check uses catalogue evidence from one pair and leaves the biological effect unestimated.

## Coverage and calibration

The separate catalogue alignment inspected 15 opportunities on paired tag views from the [T-1512](https://github.com/DenisSergeevitch/whales2human/pull/1512) panel. Five lacked bracketing clock links, three lacked reciprocal B role evidence and one had conflicting B roles. Six aligned and three contained a provisional timely B on the other tag, including two unresolved by the primary follow-up rule. No primary window showed the template that this check could contradict. The two catalogues share annotation evidence. Continuous coverage, independent source assignment, acoustic path, wearer attachment and prior movement remain unverified here.

There were five individually deletable controls across four physical groups. A deletion here would have left two later B marks at the planned beats. No exposed window met that prerequisite, so the achievable paired dose was zero at both planned levels. The replay reports absent calibration trials rather than assigning zero detection or false-alarm rates. The individual deletion counts are an opportunity audit, with no simulated result inferred from the five controls.

## Replay

Use Python 3.11+ and the [original S19A CSV](../../SOURCES.md#s19a-retagged-deployment), without editing columns or normalizing its bytes. Both programs verify the checksum independently. The scorer uses the annotated onset and click intervals, labels and bout fields to find, match and describe marked sequences. The checker independently reconstructs all 48 windows, the planned return classifications, the one pair, the zero paired deletion opportunities and the post hoc first-beat marks. An optional private case file checks exact opportunity, pair and first-beat mark identities.

```sh
python -I -X utf8 experiments/recheck-wearer-clock-slot-skip/score.py path/to/retag.csv --cases path/to/private/cases.json
python -I -X utf8 experiments/recheck-wearer-clock-slot-skip/check.py path/to/retag.csv --cases path/to/private/cases.json
```

The source is Assayag, Gero, Paradise and Diamant's 2026 retagged table from Dominica Sperm Whale Project recordings. [Release and digest](plan.md#inputs-and-grouping) are pinned. The CSV has no identified separate data licence. The repository includes original code, aggregate counts and source line locators for the matched pair. The decisive next sample requires independently assigned tagged whales and verified coverage of continued activity at every predicted beat, with more cue and control opportunities across multiple encounters.
