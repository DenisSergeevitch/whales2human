# A steady clock with missed ticks fits 33 of 91 Gulf pauses at 10% tolerance

T-5974 · [#5974](https://github.com/DenisSergeevitch/whales2human/pull/5974) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/4d06a1c4d468b0d7dd5bcb070b5e5518b8792425/experiments/pause-multiples/plan.md) · [Analysis](../../experiments/pause-multiples/analysis.py) · [Output](../../experiments/pause-multiples/result.txt) · Related [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738), [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722), [#2698](https://github.com/DenisSergeevitch/whales2human/pull/2698)

**A regular grid can fit 33 of 91 Gulf rows at ±10%, below the proposed half. In 47 the earlier gaps alone defeat this account.**

[The Gulf catalogue follow-up](../../discoveries/coda-new-places.md) describes a late final click after a fairly even sequence. [Previously missed clicks](../current/ending-sound.md) suggest checking how often the pause could span several ordinary intervals.

Among 3,337 rows at five to seven clicks, 91 meet the shape, across 19 date blocks. The length screen excluded 1,662 rows. The same constant period must fit the prefix and the long gap divided by an integer from three to six. This allows two to five missing ticks.

| Period tolerance | Prefix already fails | Complete fit | Compatible with two or more integers |
| --- | ---: | ---: | ---: |
| ±5% | 74 | 13 | 0 |
| ±10% | 47 | 33 | 0 |
| ±15% | 19 | 68 | 13 |

At 10%, 30 of the 33 matches span three periods and three span four. G0296 admits a fit and G0003 does not. In 73 cases we can replace the last interval by another from the same block and length. The actual fit count is 29 against 26.57 expected from such replacements. The number of successes alone gives little reason to assign a special role to that last interval.

## Scope and check

Period intersection and an independent scaled range check agree. Single-block omissions leave 26.67–39.29% compatible. A looser 15% tolerance admits 68 rows. A mathematical fit does not show that any click was actually missed.

**Next test.** Look for independent waveform arrivals at the predicted missing positions, with equally spaced decoys outside each pause and a detection control.

## Replay

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) via NOAA NCEI and @Tenischev’s [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) catalogue. Tested compatibility of [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738) late pulses with a regular train containing unlisted ticks. Related work [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738) · [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) · [#2698](https://github.com/DenisSergeevitch/whales2human/pull/2698).

Run `python3 -I experiments/pause-multiples/analysis.py` from the repository root (Python 3.11+). Compare with [the checked output](../../experiments/pause-multiples/result.txt) and [the plan](../../experiments/pause-multiples/plan.md). The script verifies the catalogue checksums and prints all group counts. Each block joins consecutive recording and UTC dates across recorders within one sea. Omissions measure influence on these reused tables. They give no sampling interval over whales. Neither caller identity, reception nor a behavioral response was measured.
