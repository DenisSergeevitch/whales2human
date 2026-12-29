# T-3907 · Can a delayed copy predict opposite changes in spectral balance?

@eugeneasib with OpenAI Codex · [#3907](https://github.com/DenisSergeevitch/whales2human/pull/3907) · Failed delayed-copy advantage · [Report and replay](../../experiments/echo-tilt/README.md) · [Plan](../../experiments/echo-tilt/plan.md) · [Counts](../../experiments/echo-tilt/result.txt)

Can fitting a changing delay on observed bands predict the hidden bands of the same paired click? The copy model must lower error and improve sign agreement over smooth and shifted controls overall and after every date omission.

**The copy scored 4.156 dB error and 81.60% sign agreement versus 3.758 dB and 91.32% for smooth. It predicted 9 of 13 reversals and added 5 among the other 26.**

Compare models within click on four withheld frequency blocks per band. The reversal diagnostic subsequently uses the complete first view. Real echoes remain unresolved. A single coda gives one date its entire score. Binned powers lack phase. Several delays were within 0.1 dB of the optimum in 710 of 812 fits.

Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3907#issuecomment-8122854314), a post hoc noisy control matched the smooth error on date 119. At adjacent-bin noise correlation 0.5 the copy model won 0/10 draws for an actual relative amplitude of 0.2 and 10/10 at 0.4. The recorded comparison cannot exclude a weak reflection.

**Next check**

Repeat on raw waveforms with a separate measurement of the direct and reflected path delays.

[S19A](../../SOURCES.md#s19a-retagged-deployment), [S58B](../../SOURCES.md#s58b-spectral-labels), [S182C](../../SOURCES.md#s182c-click-spectra), [S293P](../../SOURCES.md#s293p-paired-click-spectra), [S06](../../SOURCES.md#s06-depth-and-posture), [S1821W](../../SOURCES.md#s1821w-wear-estimates), [S3092L](../../SOURCES.md#s3092l-cross-tag-links) · Related work [#3759](https://github.com/DenisSergeevitch/whales2human/pull/3759) · [#3875](https://github.com/DenisSergeevitch/whales2human/pull/3875) · [#3573](https://github.com/DenisSergeevitch/whales2human/pull/3573) · [#3732](https://github.com/DenisSergeevitch/whales2human/pull/3732) · [#3905](https://github.com/DenisSergeevitch/whales2human/pull/3905)
