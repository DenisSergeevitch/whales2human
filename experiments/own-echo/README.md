# T-2731 · Own echo of the surface

Page: [Does a sperm whale keep its clicks off the echo of the surface?](../../theories/failed/own-echo.md) · [Plan](plan.md)

Input: `clall.txt` of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. No license is stated, so it is linked only. Python 3 with NumPy. Each command takes under half a minute.

```sh
mkdir TAGS
python3 -I split.py clall.txt TAGS
python3 -I score.py TAGS sw14,sw15,sw16
python3 -I score.py TAGS pm10,pm13,sw01,sw02,sw03,sw05,sw08,sw09,sw10,sw17,sw18,sw19,sw20,sw21
python3 -I score.py TAGS pm10,pm13,sw01,sw02,sw03,sw05,sw08,sw09,sw10,sw17,sw18,sw19,sw20,sw21 --plant .03
python3 -I score.py TAGS pm10,pm13,sw01,sw02,sw03,sw05,sw08,sw09,sw10,sw17,sw18,sw19,sw20,sw21 --plant .1
python3 -I check.py TAGS pm10,pm13,sw01,sw02,sw03,sw05,sw08,sw09,sw10,sw17,sw18,sw19,sw20,sw21
python3 -I which_click.py TAGS pm10,pm13,sw01,sw02,sw03,sw05,sw08,sw09,sw10,sw17,sw18,sw19,sw20,sw21
```

Expected: `+0.13% (95% over tags -1.56 to +1.85)` for the vote, `-2.08%` for 2014 to 2016, `-2.80% (95% over tags -4.46 to -1.22)` with 3% planted, `-9.60%` with a tenth planted, `+0.3% (95% -1.6 to +2.5)` from the second program, `+0.06% (95% over tags -1.64 to +1.88)` for the next click alone from `which_click.py`. Outputs are in [results](results/). `score.py` keeps a tag with 500 clicks below 300 m or more, `check.py` one with 500 usable gaps, so the numbers of tags differ by one or two.

`score.py` is frozen. Its first line speaks of the next click, but it counts the later click nearest to the echo, whichever it is. `which_click.py` was added at review on 25 December 2026. It shows which click that is and scores the next click alone.
