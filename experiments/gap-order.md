# Does interval order help forecast a seventh click?

[Track T03](../theories/current/endings.md) · Related to [W04](../discoveries/fourth-click.md). At click four, preserving the positions of three intervals reduced average Brier loss on 12 of 13 Dominica dates compared with sorting the same intervals. This covers all eligible openings. W04 tests a narrower shape and a different comparison.

## Reproduce

Run `python3 -I -B experiments/gap_order.py "$D/S01/sperm-whale-dialogues.csv"` with the [pinned S01 input](README.md#start-with-one-file) from [Sharma et al.](../SOURCES.md#s01-dominica-dialogues). Standard library only. See the [local pre-score plan](gap-order-plan.md). The first seven dates each use the other six for training. Each later date uses all seven development dates. The six later dates have already been analyzed in the project.

Of 3,840 annotations, 757 came from other views, 14 shared an exact start on the selected tag, 49 had fewer than four clicks and 10 failed the 15 ms gap floor. One tag per date limits duplicate views. Keep original S01 counts, including row 110 without W04's reconstruction. Speaker identities are unused. The target is the annotated count.

Each method finds 25 nearby training calls in log-gap space and predicts (1 + number reaching seven) / 27. Subtract ordered loss from sorted loss before averaging across dates. Positive gain favors chronological order.

```
Input 3840 excluded {'short': 49, 'invalid_gap': 10, 'shared_onset': 14, 'other_tag': 757}
tag       n hits   sorted   ordered     gain
sw106a  106   30 0.020770 0.017833 +0.002938
sw114b   50    0 0.004664 0.002579 +0.002085
sw119a   93    3 0.020075 0.017523 +0.002552
sw061b 1242  108 0.026838 0.027020 -0.000181
sw078a  185   29 0.092100 0.081971 +0.010129
sw085a  429   33 0.025686 0.021065 +0.004620
sw090a  329   35 0.042607 0.040218 +0.002389
Mean gain +0.003504, wins 6/7, drop-one range +0.002400 to +0.004119
Dates 7 0.033249 0.029744
Events 2434 0.032749 0.030666
Largest loss increase, row, outcome, sorted, ordered 0.49382716049382713 129 1 0.6666666666666666 0.2222222222222222
tag       n hits   sorted   ordered     gain
sw091b  129    7 0.048819 0.043470 +0.005349
sw097a   44    5 0.012938 0.004552 +0.008386
sw100b  166   23 0.072355 0.069463 +0.002892
sw115b   38    6 0.011046 0.002130 +0.008916
sw133b  157   23 0.066551 0.063292 +0.003259
sw134a   42   10 0.068293 0.067803 +0.000490
Mean gain +0.004882, wins 6/6, drop-one range +0.004075 to +0.005761
Dates 6 0.046667 0.041785
Events 576 0.056622 0.052438
Largest loss increase, row, outcome, sorted, ordered 0.2592592592592593 2814 0 0.37037037037037035 0.6296296296296297
Pass both checks True
```

Both planned screens passed. Removing one date from either average leaves the gain positive. As a secondary check added after scoring, equal weighting of calls also favors order, with smaller gains. On sw061b, which contributes 1,242 development calls, keeping order slightly worsens the score. At row 129 a 20-click call received probability 0.222 instead of 0.667. At row 2814 a six-click call received 0.630 instead of 0.370.

Sorting removes position and changes which neighbors are close. The improvement may reflect common coda types or recording conventions. Repeated bouts and overlapping training sets limit independence. There is no test here of a listener or of intended meaning. Freeze both predictors and check independently annotated recordings from a new group before generalizing.
