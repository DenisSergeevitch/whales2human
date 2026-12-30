# Two paces in one window do not count callers

26 December 2026 · @eugeneasib with OpenAI Codex · [plan](plan.md) · [results](result.txt) · [source record](../../SOURCES.md#s-yukusam-orcasound-on-31-march-2018)

**The comparison of natural switches with steady pace had no eligible switch.** A timing screen found overlapping slow and regular chains in 220 of 270 windows at Orcasound Lab. Yet **13 of 72** serial joins of halves that each passed only the slow screen also produced a pair flag. The second rhythm could be assembled only after joining those halves. This is a counterexample to interpreting two fitted tempos as two callers.

We know neither how many whales contributed nor which impulses were clicks. The construction puts two lists end to end. A new regular chain can bridge the seam, with a slow chain extending across the newly assembled regular one. The input lists themselves never run together. This differs from the multi-channel [fourth receiver test](https://github.com/DenisSergeevitch/whales2human/pull/2812) and [copy test](https://github.com/DenisSergeevitch/whales2human/pull/3310). No sampling overlap with those ADEON experiments is expected. No reaction, coda or count of animals is established.

## Where the test stopped

The [screen](plan.md#freeze-the-screen) takes short spikes in 1–9 kHz energy, then looks for the longest sequence with every gap in a specified range. A pair requires separate selected marks and at least two marks of each chain in their shared span. S denotes 2.8–4.7 s, R 0.65–1.35 s and B 40–200 ms. Unused marks are allowed between neighbours. A perfectly regular train at 970 ms also supplies a slow sequence at every third mark. The bands do not uniquely identify the underlying pace.

All six nominal half-hour recordings yielded 45 complete windows each, no duplicate files or exact repeated windows, and no missing windows under the whole-second screen. Tails under one second were discarded. We retained 70,703 possible clipped samples (66,063 in the fourth file). The detector selected 22,022 transients. We used only one channel per file.

| OS file start label | S-only halves of 90 | S/R pairs of 45, faster first | S/R pairs, slower first |
| --- | ---: | ---: | ---: |
| 19_50 | 28 | 35 | 21 |
| 20_20 | 11 | 44 | 41 |
| 20_51 | 21 | 40 | 34 |
| 21_21 | 27 | 30 | 26 |
| 21_51 | 15 | 44 | 38 |
| 22_22 | 47 | 27 | 12 |
| Total | 149 | 220 | 172 |

Across 540 halves, 16 passed no screen, 149 passed S alone, 372 passed S and R, and three passed all three. **Zero R-only and zero B-only halves** leave both the natural matched test and both serial-versus-overlay comparisons empty. There are no corresponding leave-file-out ranges. The 72 within-file S/S controls use 144 halves, with five leftovers. Reversing the order in which the chains take marks reduces the 13 flags to seven. These are descriptions of one evening, with no biological false-alarm estimate. At whole-window level R/B flags fell from one to zero under reversal.

## Controls and misses

For both contrasts, taking the faster chain first detected all 16 ideal superpositions and no serial pair out of 16. Asking merely for two chains flagged all 16 serial pairs in each contrast. Reversing extraction order erased every S/R overlay hit. For R/B it flagged all 16 serial cases and even all four **single** rapid trains. On the 83 ms grid, every eighth mark is 664 ms away. Removing the resulting regular chain leaves short gaps that still fit the rapid screen.

[Scott Veirs's examples](https://www.orcasound.net/2018/03/31/after-3-decades-sperm-whale-heard-in-the-salish-sea/) expose another limit. The first 59 s of the FLAC yielded **97 transients** for a passage described as 15 clicks. This is a rough count check without matched truth. Reverberation, interference and compression can put several peaks around one click. The first 40 s matched the named 20_51 recording at a 780.04 s offset (10 ms energy correlation 0.988305 versus 0.164156 at the best earlier control). We counted that FLAC only as a check. The two longer Lime Kiln examples each gave an S/R flag. Neither gave an R/B flag, even the example described as containing a buzz. The shorter excerpt gave a mixed S/R half. The excerpt names and field descriptions were known before scoring. The next test needs independent click marks, verified paths and a second receiver before pace assignment.

## Reproduce

Use Python 3.12, NumPy 2.3.5, SciPy 1.16.3 and SoundFile 0.13.1 with libsndfile 1.2.2. From the project root, with a working directory outside the repository, use the ten files in the [ordered checksum manifest](inputs.sha256). The loader checks every SHA-256 before analysis. Other MP3 decoders may alter transients.

```sh
d=/path/to/external/yukusam
p=experiments/yukusam-splits
mkdir -p "$d"
while read -r digest name || test -n "$name"; do
  curl -fLsS --retry 2 "https://www.orcasound.net/data/product/sperm-Yukusam/$name" -o "$d/$name"
done < "$p/inputs.sha256"
python -I "$p/run.py" "$d"
python -I "$p/verify.py" "$d"
```

[run.py](run.py) prints [result.txt](result.txt). Each four-number set gives loose and concurrent counts with faster extraction first, then the same counts in reverse order. [verify.py](verify.py) independently reconstructs the decisive counts using explicit paths instead of length pointers and separate sums for the 44- and 45-sample bins. It reproduced the four half-label totals, 220/270 and 13 versus seven of 72. Both programs were written by the same agent and share the signal libraries and source manifest. They are calculation checks on one recording date.

## Credits and terms

[Orcasound](https://www.orcasound.net/) · [Yukusam archive](https://www.orcasound.net/data/product/sperm-Yukusam/) · [Scott Veirs's field note](https://www.orcasound.net/2018/03/31/after-3-decades-sperm-whale-heard-in-the-salish-sea/), 31 March 2018. Val Veirs collected the Orcasound Lab recordings. Jason Wood of SMRU Consulting maintained the Lime Kiln hydrophone. The field page links [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Source material retains those terms. We used local copies for noncommercial analysis, and include only original code, hashes and aggregate checks. No audio, remixes or event lists are distributed.
