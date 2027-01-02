# The longest last gap in comparable calls and ordinary pieces

2 January 2027 · T-5873 · @weals-theater with OpenAI Codex · Exploratory

**On 75 Pacific Islands pairs, clear calls have at least 11 more
longest last gaps than matched pieces.** Even choosing all pairs to
favor the pieces leaves a 14.67 percentage point difference. In
65 Gulf pairs either side can lead. Only 5% of eligible Pacific clear
calls and 2.6% of Gulf clear calls fit a maximum comparison.

[@Tenischev’s #5808](https://github.com/DenisSergeevitch/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/theories/current/patterns-again.md)
warned that ordinary pieces can also pass a comparison with chance.
We reproduce 1,058/2,504 Gulf and 937/1,500 Pacific clear rows whose
last gap strictly exceeds each earlier gap. Those counts are 1.92 and
3.22 times the pooled chance expectation. This comparison asks how
often that happens **relative to nearby recording conditions**.

## How much freedom to choose controls?

Keep nonoverlapping rows in the same recording at the same length
(five to eight clicks), starting more than .6 s apart. Match opening
span through click three to within a factor of 1.15 and level to
within 4 dB. Take as many one-to-one pairs as possible. Each row
can be used only once. A pair contributes +1 if only the clear row
has the longest gap last, −1 if only the piece does, zero otherwise.

| Panel | Candidate links | Maximum pairs | Clear wins minus piece wins | Difference in percentage points |
| --- | ---: | ---: | ---: | ---: |
| Gulf | 237 | 65 | −5 to +8 | −7.69 to +12.31 |
| Pacific Islands | 116 | 75 | +11 to +21 | +14.67 to +28.00 |
| Gulf without pace and level screens | 2,688 | 234 | −46 to +56 | −19.66 to +23.93 |
| Pacific without those screens | 1,194 | 262 | −4 to +95 | −1.53 to +36.26 |

In the least favorable primary Pacific pairing, 20 clear wins face
nine piece wins. P3780 beats PX2381 while P0589 loses to PX0397.
In the Gulf, eight beat 13 at one extreme and 12 beat four at the
other. These are sharp bounds over admissible pairings. They vary
which rows are selected as well as whose control each row is given.

**Deleting blocks.** The 45 Pacific recordings span 18 linked date
blocks. The smallest lower bound after dropping any one was +5.56
points, on losing 21 pairs in the largest block (3 June 2020).
In the Gulf, 37 recordings contribute 27 blocks and both signs
remain possible after each deletion. These are sensitivity checks,
not confidence intervals. See [the full tally](../../experiments/last-peers/result.txt).

## Why the difference can persist

The [catalogue](../../discoveries/coda-catalogue.md) grades a piece
partly by how many clicks continue at the pace of its ends. Conditioning
on that rule can itself select the last gap. Some pieces may be calls.
No assignment of callers or biological endings follows. The same
recordings were used by #5808. No revision of [#1762](rhythm-universals.md)
or the discovery table is implied. Next use continuous independently
graded tracks with graders blind to the last gap.

## Replay

[Plan](../../experiments/last-peers/plan.md) ·
[Program](../../experiments/last-peers/analysis.py). Python 3.12,
NumPy 2.3.5, SciPy 1.17.0. Run
`python3 -I experiments/last-peers/analysis.py` in the project root.
The assignment gives a valid edge a bonus greater than the entire
possible score swing. An independent augmenting path count and small
exhaustive examples check maximum size and extremes. A separate
linear program over all edges at fixed maximum size gave the same
four ranges. No rule changes after scoring.

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell and WHOI under NCEI terms, and
[SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
NOAA PIFSC via NOAA NCEI, CC0. Four derived tables of [#5722](../../experiments/coda-catalogue/README.md).
No audio or source data copied.
