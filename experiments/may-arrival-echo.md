## Can the rule recover an added reflection?

**Sometimes, even with the exact delay hidden from the detector.**
On the same 52 unresolved pairs an equal-amplitude copy 5 ms later
gave 11 exact recoveries. At 80% amplitude it gave four. Even a known
5 ms copy often went undetected by the two-row rule.
[Pre-run plan](may-arrival-echo-plan.md) · [Replay](README.md#may-arrival-echo)

### A known delay in the original sound

Keep both dates, the 52 original pairs and every #988 cutoff. For each
file use the mono signal plus a scaled copy delayed by D samples, using
the actual preceding audio. This is an idealized extra path applied to
both voices, background noise and any existing echoes. The calculation
uses wide integers without clipping. The search never sees D. No source
recording was edited. No new encounters.

Require the original two-row pass, with two accepted offsets more than
120 samples apart on at least one row. Count a pair once if a separation
on either row equals D exactly. A near miss is 1–15 samples off
(up to 0.25 ms) without an exact hit. No credit for near misses.
The same 15 collision exclusions remain in every condition, leaving 37
testable pairs. Of these, 26 originally lacked at least one accepted
time and 11 had just one combination.

| 5 ms, same polarity | 20 May (21 pairs) | 23 May (16 pairs) | Exact / 37 | Near only | No two-row challenge |
| --- | ---: | ---: | ---: | ---: | ---: |
| No copy | 0 | 0 | 0 | 0 | 37 |
| Half amplitude | 0 | 0 | 0 | 0 | 37 |
| 80% | 4 | 0 | 4 | 1 | 32 |
| 90% | 3 | 4 | 7 | 2 | 28 |
| Equal | 6 | 5 | 11 | 1 | 25 |

The planned contrast holds on these recordings. At equal amplitude
the split is **10/11** from the original single-combination group
versus **1/26** from the incomplete group. At 80% the split is 3/11
and 1/26. All four 80% hits are on May 20 in sw140b clips 11 and 12.
Only three have an accepted unmixed anchor for the row that matched.
On May 23 there were zero challenges at 80% and six at equal amplitude.
Only the latter of these two settings meets the five-pair minimum.
The held-day shifted-control guard passes at both settings (123/169
real bests and 0/338 displaced). No date-wide sensitivity estimate.

**Where the pair rule loses hits.** In a post-score breakdown at
equal amplitude, 23/37 pairs have the exact separation on at least
one row. In 12 of these, the partner lacks an accepted onset. These
12 remain failures. Of the 11 credited pairs, eight matched on the
other row, seven on the wearer and four on both. All 15 matching rows
have an earlier pick within 15 samples of their accepted unmixed best.
At 80%, five pairs show the delay on a row and one fails on its partner.

### A success and a miss in the same file

For sw143a_Coda_8 rows 28 and 27, the wearer row 27 gives +5 and
+305 samples relative to its first mark at equal amplitude. Scores
0.9623 and 0.9776 both clear 0.797179. The other row also passes.
**300 samples / 60 samples per ms = 5 ms.** At 80%, row 27 still
selects +5 and +305 but the later score is 0.6230. It fails, as
does the other row's rival at 0.6440. In the equal mixture, changing
which offsets are paired can cross the 0.2 s boundary. Hold row 28
at +13. The marked 198.25 ms plus (5 − 13)/60 or (305 − 13)/60
gives 198.12 or 203.12 ms. This is a synthetic change only.

For the closest pair in that file, rows 31 and 30, even the equal copy
fails. The best score on 31 is 0.6284. Row 30 gives a separation of
304 samples. Neither a near separation on one side nor a strong injected
copy cures the missing partner. In clip 7 rows 9 and 8, both separations
are 301 samples at equal amplitude, a near miss under the exact rule.

### All settings

Each cell is **exact / near only / other accepted spacing** among 37.
Subtract the sum from 37 for the number without a challenge. These are
repeated perturbations of the same material. A minus sign inverts the copy.

| Amplitude multiplier | 3 ms | 5 ms | 7 ms |
| --- | ---: | ---: | ---: |
| +0.5 | 1 / 2 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| +0.8 | 3 / 6 / 1 | 4 / 1 / 0 | 3 / 1 / 0 |
| +0.9 | 4 / 6 / 0 | 7 / 2 / 0 | 7 / 4 / 0 |
| +1.0 | 7 / 3 / 0 | 11 / 1 / 0 | 10 / 2 / 0 |
| −0.5 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| −0.8 | 2 / 2 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| −0.9 | 1 / 8 / 0 | 4 / 2 / 0 | 2 / 8 / 0 |
| −1.0 | 4 / 6 / 0 | 10 / 2 / 0 | 6 / 5 / 0 |

None of the mixtures matched either incorrect grid delay exactly.
Zero challenges without an added copy follows from selecting these 52.
Neither control estimates a natural false-positive rate. For isolated
nonoverlapping pulses, an 80% amplitude copy gives only 64% energy,
below the floor. In real mixtures overlapping waveforms can reinforce
or cancel. The sign matters, and the finite search can truncate late
copies. This tests recovery of a known spacing in a constructed signal.
It cannot confirm or exclude a natural reflection or identify the caller.
