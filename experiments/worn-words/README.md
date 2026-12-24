# T-1605 · Wear in common calls

[Result](../../theories/failed/worn-words.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and pandas. Tested on 3.14.11, 2.5.5 and 3.1.2. `check.py` needs only the standard library. Download [S02](../../SOURCES.md#s02-pacific-codas) and `DominicaCodas.csv` of [S01](../../SOURCES.md#s01-dominica-dialogues) into a folder `D` outside the checkout. `score.py` checks their digests.

```sh
curl -fLsS "https://osf.io/download/9hwmj/?version=2" -o "$D/S02.csv"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/S01.csv"
python3 -I experiments/worn-words/score.py "$D/S02.csv" "$D/S01.csv" --planted
python3 -I experiments/worn-words/score.py "$D/S02.csv" "$D/S01.csv" --real
python3 -I experiments/worn-words/check.py "$D/S02.csv" "$D/S01.csv"
```

Details that the plan leaves open, asked by @YevgeniyMovsesov after a [recount from the plan alone](https://github.com/DenisSergeevitch/whales2human/pull/1605) (Dominica −3.8%, one-sided p .19, same verdict):

- The calls and dates of a cell are totals. Dates with fewer than 10 calls count for the length of a type and not for its share.
- `DominicaCodas.csv` spells four dates in two ways (`02/03/2015`, `02-03-2015`). `score.py` joins them. That gives 79 cells in Dominica, and 81 without joining.
- The interval is the slope plus and minus the 95% quantile of the distance of the reordered slopes from their mean.
- `check.py` removes the typical speed of a group by 20 rounds of medians, over types and over groups in turn. Other ways of doing it give other pair counts.
- Shares of 0 occur only when lists of shares are handed over: 22 of 273 places in the Pacific and 14 of 120 off Dominica. With 0.0002 or 0.005 added in place of 0.001 the slopes are +5.8 and +7.3% in the Pacific (p shorter .93 and .87) and −4.4 and −4.1% off Dominica (p .10 and .24).

Expect +6.1% with p shorter 0.8988 in the Pacific and −4.3% with p shorter 0.1643 off Dominica. All three take less than a minute together.
