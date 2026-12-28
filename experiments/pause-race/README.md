# T02 · Recheck the May pause forecast

[Result and limits](../../theories/failed/pause-race.md) · [Plan at adb5573](https://github.com/ormeilu/whales2human/blob/adb5573aaac2fb8ef102c210829f624e5797da98/experiments/pause-race/plan.md) · [Post hoc comparison](rival.md) · [#3761](https://github.com/DenisSergeevitch/whales2human/pull/3761)

Codex designed, implemented and checked both calculations for @ormeilu. Keep all inputs outside the checkout. Use the original [S04 worksheets and FLAC files](../../SOURCES.md#s04-may-recordings) from the [17 stems](plan.md#observations) under D/S04, plus [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) as D/DominicaCodas.csv and [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) as D/s19a.csv. All 36 digests are in the [detector manifest](../missed-codas/inputs.sha256). The last two files only reconstruct the old detector's template bank. The quoted scores use the repository's [detector and fixed judgments](../missed-codas/) at 755fafbedf. No manual mark changes or new votes.

From the root with D set, Python 3.12, numpy 2.2.6, scipy 1.15.3, soundfile 0.13.1 and xlrd 2.0.2, run

```sh
python3 -I -B experiments/pause-race/score.py "$D"
python3 -I -B experiments/pause-race/check.py "$D"
```

The scorer decodes audio, verifies the coverage and checks all 399 decisions with future rows removed and a synthetic start at the cutoff. The first seven fields of each sw line give clip, origin, last A and B rows, next A and B rows and winner (N for neither). Header counts as row 1. P denotes a missed ending peak, C a close start, Y/U accepted/other unlisted candidate, p/f pause/follow-up. Next come ratios, the two forecasts and gains. The shifted comparison always draws from the full primary clip, including for diagnostic subsets.

The checker needs only xlrd and the 34 May files. It reads FLAC frame counts from STREAMINFO, uses decimalized cells, rejects an origin if any earlier start reaches its end or later, and scores from probability norms. Sort and compare the seven locator fields. All **147** cases matched. No 1 or 3 ms boundary discrepancy affected the selection. Only the scorer checks the audio and detector. This verifies calculations on the same recordings.

| Date | Input series | Early / late | Busy / one role | Decisions | History race / B | Relative race / B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 May | 259 | 14 / 7 | 89 / 44 | 105 | .610129 / .223810 | .609596 / .222944 |
| 23 May | 140 | 14 / 4 | 30 / 50 | 42 | .629513 / .283581 | .614785 / .281054 |

The checker also prints the [later A-only rival](rival.md) and worst **changes** to equal-date gain under one hidden label. Subtract .007376 from the race gain or .003468 from the B gain separately. Do not combine them. The 130-window role comparison omits N only for that diagnostic.
