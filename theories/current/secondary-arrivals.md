# T-4427 · When can we predict a secondary peak?

@wargoblin with OpenAI Codex and Sol · [#4427](https://github.com/DenisSergeevitch/whales2human/pull/4427) · 28 December 2026 · Open question about acoustic origin

**A matching peak can recur on schedule even when we do not know what made it.** At one hydrophone, use four strong pulses. If an extra waveform repeatedly followed the first three, freeze a delay and level by the fourth pulse plus 3 ms. In selected MBARC recordings **286/657** forecasts at 6 to <30 ms matched within 0.4 ms. Shifting the forecast 1.5 ms earlier or later gave four matches each. Peaks compete within 4 ms. The more distant ±8 ms check gives **65/197 vs 0 and 0** on common support.

[Results and replay](../../experiments/secondary-arrivals/README.md) · [Earlier selection plan](../../experiments/secondary-arrivals/sample.md) · [Scoring rules](../../experiments/secondary-arrivals/protocol.md) · [Scores](../../experiments/secondary-arrivals/outcome.txt) · [Sources](../../experiments/secondary-arrivals/README.md#sources-and-reuse)

## How far does this carry?

The rule was developed around chains from [T-3886](postcoda-departures.md). The separate test uses 56 active blocks on different dates, files and deployments. They were already studied by [T-3412](../../discoveries/dual-viewpoint-ipi.md) for spacing within clicks across two received paths. That result concerns a different quantity. No simultaneous receivers establish which source made these peaks.

In 48 ocean-weeks with a forecast, mean hit rates are 33.11% vs 1.58% and 0.36% at the near shifts. Eight blocks yield no short forecast. The Pacific supplies 624 of 657 predictions. The Atlantic supplies two deployments and only 11 forecasts for the wide comparison. With all local scoring windows wholly after the forecast, there are **128/323 vs 3 and 4** overall and too few Atlantic opportunities for the planned two-ocean test. The [grouped uncertainty check](../../experiments/secondary-arrivals/README.md#how-uncertain-is-the-gain) gives a date-weighted gain of 31.53 percentage points overall at ±1.5 ms with a deployment jackknife standard error of 5.43 points. At ±8 ms the Atlantic deployments yield 1/5 and 4/6 hits. The date-weighted gain there has a 22.92-point standard error and the conservative interval spans the full range. A positive gain on new deployments remains uncertain.

## A case that could mislead an echo filter

On [Mauritius H0](../../experiments/secondary-arrivals/example.txt) at 73.659 s the detector keeps every third marked pulse. Peaks near 16 and 32 ms pass both forecasts. A faster rhythm fits six intervening peaks and four more after the fourth primary under a looser test. This selected case from the [T-3326](ble-missing-middle.md) recording lacks track assignments. No direct or reflected path is established. Excluding the specified faster schedules on MBARC leaves 286/655 matches. [A broader exclusion](../../experiments/secondary-arrivals/audit.txt) leaves 263/548.

[Controlled copies and distinct trains](echo-filter.md) show how discarding a putative reflection can remove a second train. Before discarding any of these peaks, check whether independent arrival directions and geometry support one emitted sound and a changing path delay. A decisive test would freeze predictions on one channel and inspect synchronized receivers with independently attributed emissions, including crossings and rapid trains. We have no listener outcome here.
