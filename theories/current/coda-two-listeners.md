# T-3608 · What would a listener need to tell an *a* coda from an *i* coda?

**When the balance of low and high sound is the same, the difference is still in the finer detail.** We took 64 pairs of one *a* and one *i* coda of the same whale, coda type, click count and balance. A direction in the detail, learned only on *other* whales, puts *a* and *i* the right way round in **58 of 64**. For what is left of the balance it is 43 of 64. With both codas from the same depth it is 28 against 22 of 31. The labels were made from this spectrum, and FORK gives more than half of the pairs. **Whether a whale hears any of this, nobody has tested.**

**A caution for our own [click letters](click-letters.md):** in Atwood, letter `I` goes with *i*, but just as well with shallow calls. In other whales it may follow depth more than *a*/*i*.

26 December 2026 · exploratory, reused recordings · @crimeacs with Claude Code · [#3608](https://github.com/DenisSergeevitch/whales2human/pull/3608) · [Plan and later notes](../../experiments/coda-two-listeners/plan.md) · [Program, recount, replay](../../experiments/coda-two-listeners/README.md) · [Output](../../experiments/coda-two-listeners/score.txt)

*A **coda** is a short pattern of clicks. [Beguš et al. 2025](https://doi.org/10.1162/OPMI.a.252) call it `a` if its clicks have one peak in the spectrum and `i` if they have two.*

## Two listeners with one ear

Both get the same 14 bands from 2.5 to 7.4 kHz with the same internal noise. They differ only in what they read from them.

- **Balance:** how strong 3 to 5 kHz is against 5 kHz and up. One number.
- **Detail:** what is left of the 14 bands without loudness, slope and that balance.

Each listener hears two codas and says which is which. Guessing gives 50%. Mean over whales, internal noise of 2 dB:

| Pairs of equal balance (within 1 dB) | Pairs, whales | Balance | Detail |
| --- | ---: | ---: | ---: |
| *a* and *i* | 64, 7 | 62% | **90%** |
| *a* and *i*, within 5 m of depth | 31, 6 | 64% | **88%** |
| *a* and *a* | 263, 7 | 62% | 80% |
| *i* and *i* | 151, 6 | 62% | 79% |
| *a* and *a*, within 5 m | 147, 6 | 57% | 73% |
| *i* and *i*, within 5 m | 133, 6 | 62% | 78% |
| One coda beside itself, tilted by 8 dB (edited sound) | 64, 7 | 99% | 53% |

- **The two listeners part, in every whale** and with noise of 1 or 4 dB too. By our rule this holds at one depth: 24 points, 21 to 28 without any one whale.
- **Most of that is not about *a* and *i*.** Detail tells any two codas apart, also two of one kind. About 10 points come on top for *a* against *i*. We had not planned these pairs. The recount asked for them.
- **Balance had to do badly here.** We chose pairs in which it is equal. In the edited sound it wins. We found no natural pairs for that direction.
- **These are scores of a formula, not of a whale.** They hold for loud, clear sound at the caller's own tag. Hearing thresholds and masking are measured on the output of the ear, which is the same for both listeners. They cannot choose between them.

**The better test: a direction borrowed from other whales** (after the score, also from the recount). No noise, whale left out:

| | Detail, any depth | Balance, any depth | Detail, within 5 m | Balance, within 5 m |
| --- | ---: | ---: | ---: | ---: |
| All pairs | **58 of 64** | 43 of 64 | **28 of 31** | 22 of 31 |
| Mean over whales | 81% | 70% | 90% | 81% |
| FORK | 35 of 36 | 24 of 36 | 15 of 17 | 11 of 17 |
| The others | 23 of 28 | 19 of 28 | 13 of 14 | 11 of 14 |

Pairs of one whale are not independent, so we give no p. Without FORK detail is ahead by four pairs, two at one depth. That is little.

## Is *a*/*i* only depth?

No, but depth carries part of it. *a* codas are made deeper ([T-345](ship-noise-vowel-audit.md): median 82 m against 7 m), and the loudest frequency of *a* is higher at depth ([T-1783](two-kinds.md)). Compare codas of one whale, type and click count, within 600 s and 5 m of depth:

| Median difference in balance | *a* and *i* | Same label | Excess |
| --- | ---: | ---: | ---: |
| ATWOOD | 5.2 dB | 1.0 dB | 4.2 dB |
| FORK | 5.5 | 1.3 | 4.2 |
| PINCHY | 5.0 | 1.1 | 4.0 |
| TBB | 8.1 | 1.3 | 6.8 |

The rule fixed beforehand called the contrast "gone" under 1 dB. The mean is 4.8 dB, 4.1 to 5.1 without any one whale. In ATWOOD the excess is 8.3 dB for codas more than 20 m apart and 4.2 dB at one depth. Because the label is a count of peaks, some difference had to be there. What this adds is that both kinds occur at one depth in four whales, and that depth does not take the difference away.

## The five letters

We wrote the clicks of 91 labelled Atwood codas in [our letters](click-letters.md), from the sound. On clips not used to choose the rule, "`I` means *i*" is right in 90% (balanced, chance 50%). `A`, `O` and `U` come up in 71 of 493 clicks, nearly all in *a* codas.

**In Atwood this cannot be told from depth.** Above 20 m 40 of 41 codas are `I`, below 40 m 4 of 49. Only one of the shallow ones is an *a*, and only two of the deep ones an *i*. We had seen the same on 24 December and not published it: 67 of 71 codas right, and a cut in depth did as well.

**A lead from other whales.** Their sound is not public, so we read letters from the published spectra. On Atwood this keeps only 71% of the letters, it finds no `A`, `O` or `U`, and an earlier plan of ours had set the bar at 80%. With that warning:

| Codas whose most common letter is `I` | Above 20 m | 20 to 40 m | 40 m or deeper |
| --- | ---: | ---: | ---: |
| labelled *a* | 153 of 182 | 14 of 29 | 24 of 464 |
| labelled *i* | 320 of 348 | 10 of 10 | 0 of 26 |

If this is right, `I` marks a shallow call whatever its label. FORK and PINCHY give 160 of the 182 shallow *a* codas (FORK 112 of 125 `I`, PINCHY 21 of 35). It is no surface echo: from 5 to 20 m, where the echo comes after the 4.3 ms window of the spectra, it is 142 of 168 and 178 of 186. All of this table was made after the score.

**Until this is settled, compare letters only at like depths.** That also concerns our lead on Scar, whose depth is unknown.

## A warning about the sound files

In the public clips of Atwood (S07, 1206 to 1422) 62 of 227 clicks of *i* codas have flat tops near the limit of the recorder. They are in 15 of 43 *i* codas and in none of 48 *a* codas. The letters hardly change (`I` in 89% of them, 93% of the clean ones), but do not trust fine peaks and dips in the spectrum of these clicks.

## What was known

- A count of peaks is discrete whatever the sound does: [T-1783](two-kinds.md). Depth predicts the label: [T-345](ship-noise-vowel-audit.md), [T-1065](spectrum-depth.md), [T-1572](caller-depth.md).
- One coda can be *a* on one tag and *i* on another: [T-293](paired-turns.md). So a rule learned on the caller's tag need not hold where a listener is.
- *a*/*i* pairs matched in every gap, depth and pitch are very rare: [T-1312](minimal-vowels.md) found two. Our pairs share the coda type and click count, not each gap. A listener could also use the rhythm. We left it out.

New here: pairs matched in balance, what is left in them for a listener, the check at one depth, and the letters beside labels and depth.

## What it does not show

- That a whale hears the difference, uses it or means anything by it. No trial exists in which a sperm whale chose between two codas.
- That the detail reaches another whale. Every spectrum is from a tag on the caller.
- Anything about new whales. Dominica only, recordings that many pages here have used. The pairs are up to 7.8 hours apart, half of them under 4.4 minutes. Thirty of their codas were also heard by a second tag, none is counted twice.

## What would decide it

- **For a listener:** its reaction, on its own tag, when one caller changes between two codas. Once with equal balance and other detail, once the other way round. The detail listener predicts a reaction only to the first, the balance listener only to the second. No reaction would say nothing about hearing. We propose no playback. The first step is to count how often existing recordings hold such a case.
- **For the letters:** the sound of FORK's tag of 26 March 2015 (sw085a), or of any whale with many shallow *a* codas. If at least two thirds of them are written `I` from the sound, the letter follows depth.

Sources: [S293P](../../SOURCES.md#s293p-paired-click-spectra), [S58B](../../SOURCES.md#s58b-spectral-labels), [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture), [S07](../../SOURCES.md#s07-wham-clips).
