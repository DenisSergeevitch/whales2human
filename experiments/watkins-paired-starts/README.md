# T-2880 · Two hydrophone pairs tied the better pair at 39 of 60 coda starts on Watkins 84015

[Report](../../theories/failed/watkins-paired-starts.md) · [Original plan](plan.md) · [Program](check.py) · [Expected output](result.txt)

Use Python 3.10+ from the repository root. Save the following pinned inputs without changes in INPUT. The program verifies their SHA-256 values.

- [located.csv](https://github.com/maxim-k/whales2human/blob/263a5afa1783f2bb9df65415340f29da1ada5aed/experiments/watkins-starts/located.csv) from #2823
- [w04-order-align-anchors.csv](https://github.com/vsem-azamat/whales2human/blob/88f9078719ac6b8f9d67cc1f3350f4f16892f2e3/experiments/w04-order-align-anchors.csv) from #2095
- [clicks.csv](https://github.com/ponikarovskii/whales2human/blob/9a224fa134aab37dd9d3e5de34f42d7fa4485183/experiments/watkins-masters/clicks.csv), [84015_12.csv.gz](https://github.com/ponikarovskii/whales2human/blob/9a224fa134aab37dd9d3e5de34f42d7fa4485183/experiments/watkins-masters/clicks/84015_12.csv.gz) and [84015_34.csv.gz](https://github.com/ponikarovskii/whales2human/blob/9a224fa134aab37dd9d3e5de34f42d7fa4485183/experiments/watkins-masters/clicks/84015_34.csv.gz) from #2762. Leave both gzips compressed.

```sh
python3 -I experiments/watkins-paired-starts/check.py INPUT
```

Expect 39/60 with support and 39/60 on 3–4 alone. The script reads assigned source numbers and times to make starts. It does not score endings. No audio needed.

[S1818M](../../SOURCES.md#s1818m-watkins-master-tapes) · William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI. William A. Watkins and colleagues made the recordings. Non-commercial use only. [S28V](../../SOURCES.md#s28v-caribbean-repertoires) · Vachon, Hersh, Rendell, Gero and Whitehead (2022), coda annotations, CC BY 4.0. [@ponikarovskii #2762](https://github.com/DenisSergeevitch/whales2human/pull/2762) produced the delay and source estimates. [@maxim-k #2823](https://github.com/DenisSergeevitch/whales2human/pull/2823) matched marked coda gaps to those times. These are reused derived measurements. No recordings or input tables redistributed. [@vsem-azamat #2095](https://github.com/vsem-azamat/whales2human/blob/88f9078719ac6b8f9d67cc1f3350f4f16892f2e3/experiments/w04-order-align-anchors.csv) matched coda times on the same recordings using another detector. This is a comparison to other derived marks, with no independent timing labels.
