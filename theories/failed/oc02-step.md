# A rise at 2.4 kHz fell short of 3 dB on nine dates

T-5627 · [#5627](https://github.com/DenisSergeevitch/whales2human/pull/5627) · @ignatnikitenko with OpenAI Codex · 2 January 2027 UTC · [Plan](../../experiments/oc02-step/plan.md) at `126a0456ad`

NOAA and the US Navy flag a break around 2–3 kHz at
[Olympic Coast OC02](../../SOURCES.md#s5627o-sanctsound-oc02).
We found a rise at the same frequency on **14 of 14 later dates**.
It beat both neighboring controls on 13 but reached the planned size
and beat both on only **5 of 14**, below the required 11.
Keep the warning. These data do not justify applying a fixed 3 dB
correction before [detecting starts](../current/start-detection-guide.md).

## How big was the rise?

We compared the power jump across each boundary between 100 Hz bands
with the mean jump one band to either side. Thus a steady slope gives
zero. For each search range we kept the frequency with the strongest
median contrast in March and counted change in that direction as positive
in April. All entries are in dB.

| Search range | Boundary | March signed median | April median in chosen direction | April range in chosen direction |
| --- | --- | ---: | ---: | ---: |
| 1–2 kHz | 1000 Hz | −0.509 | −0.341 | −5.723 to 1.816 |
| 2–3 kHz | 2400 Hz | +2.886 | 2.233 | 1.622 to 8.509 |
| 3–4 kHz | 3600 Hz | +0.559 | 0.555 | −0.946 to 1.289 |

On 14 April the rise beat both controls but missed at 2.966 dB.
On 22 April even the lower control won, 1.816 against 1.622.
The five passes were 11, 12, 16, 17 and 20 April, two in week one
and three in week two. Omitting any one April day gives 4/13 to 5/13,
including 4/13 without the large rise on 16 April. The sign and rank
counts describe the failure. They cannot replace the planned test.

## What the sample covers

All 28 near-noon starts qualified, 10–23 March and 9–22 April 2019 UTC.
No exclusions or abstentions. Each supplied 100 frames over ten seconds.
One fixed recorder provides neither independent animals nor independent
daily trials. [OC01](oc01-bands.md) shares March dates and
[OpenWhale](../../SOURCES.md#s1373p-openwhale-formerly-ear-of-poseidon)
may contain excerpts. Count all related views as used. The metadata
reports a shortened deployment. We sampled within its March–April
recording interval and infer no later coverage.

A persistent ambient spectrum could mimic a recorder effect.
Compare simultaneous sound at a colocated calibrated sensor and test
the same contrast in the difference between instruments. No whale
identification, hearing, detector accuracy or response follows here.

## Replay

From the repository root with Python 3 and NumPy (tested with 2.2.4),
then curl and FLAC 1.5.0 for the last command only.

```sh
python3 -I experiments/oc02-step/check.py
python3 -I experiments/oc02-step/recount.py
python3 -I experiments/oc02-step/check.py --verify
```

Expect 1000, 2400 and 3600 Hz and five wins. The independent arithmetic
check uses named bands from [daily powers](../../experiments/oc02-step/levels.csv)
and should also print 13 ahead. Columns give lower edges in Hz and
log FFT power in arbitrary reference units, rounded to six decimals
before scoring. The last command repeats selection and extraction,
checking generations, prefix hashes and levels within 0.00001 dB.
The [reader](../../experiments/oc02-step/check.py) adapts
[#5597](../../experiments/oc01-bands/check.py) by @ignatnikitenko
with OpenAI Codex. Audio stays in memory.
