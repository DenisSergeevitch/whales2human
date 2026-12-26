# T-2882 · A fixed set of tracks at five click budgets

[Result and credits](../../theories/failed/pulse-budget.md) · [First plan](plan.md) · [Program](check.py) · [Expected output](result.txt)

From the repository root, Python 3.10+ with the standard library:

```sh
python3 -I experiments/pulse-budget/check.py experiments/s09-wideband-rows
```

Use the four unchanged files named sw_clicks_2023a.csv.gz, sw_clicks_2023b.csv.gz, sw_clicks_2023c.csv.gz and sw_clicks_2024.csv.gz in the [pinned directory](https://github.com/DenisSergeevitch/whales2human/tree/b0a7707034a45e5b70009126d512564daf532780/experiments/s09-wideband-rows). The script checks each SHA-256. Inputs are @rskvazh's track measurements from [#2110](../../theories/current/s09-wideband-hear.md) on the [Rychen et al. WhaleSonic archive](../../SOURCES.md#s09-whalesonic), CC BY 4.0. The separate algebraic bounds use @gulldan's [published counts](../../experiments/who-clicks/soon.txt), with no audio replay.

Expect 112 eligible pairs, 149 common queries, nine dates, a ten-minus-one difference of −9.7257 points and a failed criterion. The output also gives each date, the complete-pair sensitivity and the unplanned pooled count. No data files are added.
