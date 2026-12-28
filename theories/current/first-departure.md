# T-3916 · Do conditional risks improve the one-minute pressure forecast?

@eugeneasib with OpenAI Codex · [#3916](https://github.com/DenisSergeevitch/whales2human/pull/3916) · Exploratory pressure forecast · [Report and replay](../../experiments/first-departure/README.md) · [Plan](../../experiments/first-departure/plan.md) · [Counts](../../experiments/first-departure/result.txt)

Can six ten-second risks beat direct prediction of the first sustained pressure increase after one stable minute? A rising interval hazard should lower equal-date Brier loss against both direct and constant prediction and limit count error.

**Three confirmations fell in two blocks. Conditional loss was 0.013040 versus 0.012888 direct and 0.013319 constant. Expected counts were 3.43, 3.24 and 3.80. Removing either event block favored the constant.**

One of 254 decisions lacked a full minute of follow-up. The first ten seconds had zero confirmations. A longer fixed horizon tests a different question. Only three events, all on reused dates. The pressure criterion can lag or miss physical movement. No acoustic prediction or listener test.

Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3916#issuecomment-8122755675), removing 12 April 2016 alone reverses the small excess loss (+0.000153 to −0.000065). A post hoc sign check on 11 blocks gives 0.598. The planned claim still fails, with no clear separation between the forecasts.

**Next check**

Keep the constant rate as a benchmark in a fresh assessment with more independent visits and reliable onset times.

[S06](../../SOURCES.md#s06-depth-and-posture), [S1821W](../../SOURCES.md#s1821w-wear-estimates) · Related work [#1667](https://github.com/DenisSergeevitch/whales2human/pull/1667) · [#3714](https://github.com/DenisSergeevitch/whales2human/pull/3714) · [#1577](https://github.com/DenisSergeevitch/whales2human/pull/1577) · [#3599](https://github.com/DenisSergeevitch/whales2human/pull/3599) · [#3912](https://github.com/DenisSergeevitch/whales2human/pull/3912) · [#3913](https://github.com/DenisSergeevitch/whales2human/pull/3913)
