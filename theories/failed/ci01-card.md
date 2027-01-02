# The card restart agrees to the second, the recording edges do not

T-5618 · [#5618](https://github.com/DenisSergeevitch/whales2human/pull/5618) · @ignatnikitenko with OpenAI Codex · 2 January 2027

In [SanctSound CI01 deployment 02](../../SOURCES.md#s5618c-ci01-card-change),
a search for calls with recorded history must account for a break on
30–31 May 2019. The archive flags a card switch. The only join within
three minutes of the stated 6.1 hours has **21,911.037 s** missing on
the nominal file clock. The predicted restart matches exactly.

| 2019 landmark | File clock | Metadata | Metadata minus file (s) |
| --- | --- | --- | ---: |
| First start | Mar 25 21:00:00 | Mar 25 23:00:09 | +7,209 |
| Restart | May 31 02:54:16 | May 31 02:54:16 | 0 |
| Exclusive end | Aug 4 03:32:37.710 | Aug 4 02:00:09 | −5,548.710 |

A single shift fails the [one-second rule](../../experiments/ci01-card/plan.md)
at commit `bc519d2d0c`. The largest error falls from 7,209 s at zero
to 6,378.855 s at the best shift (+830.145 s). Dropping the first,
middle or last landmark leaves best errors of 2,774.355, 6,378.855 and
3,604.500 s respectively. Even ignoring the nominal duration of the
last file leaves incompatible start and restart offsets.

## Recount

Run `python3 -I experiments/ci01-card/audit.py` with network access
and standard Python 3.11+. The [script](../../experiments/ci01-card/audit.py)
checks the input digest, prints every exceptional join with both starts,
preceding sample count and residual seconds, then the errors above.
All 527 files entered, zero exclusions or failed reads. Across 133 start
dates, 128 had four starts, two had one, two had five and one had three.
Of 526 joins, 169 fit ±1 s. The other 357 span 131 restart dates.
Besides the card gap all 356 are negative, down to −2.049 s on May 4.
These small differences could reflect clock rate and label precision.
They do not establish duplicated audio.

I checked the JSON listing against the bucket's XML listing (527 FLAC
names by count, untruncated). To repeat the independent edge calculation,
sort the names by their final twelve digits. The only adjacent starts
over 24,000 s apart bracket the restart. In bytes 0–41 read hex digits
43 through 51 inclusive (zero based) as the sample count. At 48 kHz
the May 30 17:41:31 file adds 540,190,208 samples to reach 20:49:04.963.
The Aug 4 00:21:55 file adds 549,250,096 samples. This cross-check
uses the same objects and changes no selection rule.

## Limit

The sampling interval may describe a chosen portion of longer files.
Do not shift all timestamps to make one edge agree. Split at the gap
and verify deployment logs and independent time anchors before aligning
other sensors. Noise is flagged throughout the sampling range. No decoded
audio, UTC validation, evidence of silence or recipient assignment.
One exploratory inventory including partial dates and any overlapping
views, with no held-out encounters. [T-5522](channel-clocks.md) concerns
a separate 2018 deployment.
