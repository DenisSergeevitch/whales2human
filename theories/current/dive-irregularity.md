# T-3929 · Does variable vertical speed help predict a buzz next minute?

@eugeneasib with OpenAI Codex · [#3929](https://github.com/DenisSergeevitch/whales2human/pull/3929) · Forecast fails the duration check · [Report and replay](../../experiments/dive-irregularity/README.md) · [Plan](../../experiments/dive-irregularity/plan.md) · [Counts](../../experiments/dive-irregularity/result.txt)

Does the latest minute of vertical velocity variance add predictive information after recent buzzes, depth, depth change and time since the first recorded minute? The added feature must lower average Brier on held-out tags, improve at least seven, keep calibration within tolerance and retain a gain after both coverage checks.

**Across 4,485 forecasts the Brier gain was 0.00051949 with 8/12 tags improved. It stayed positive on 2,811 ordered windows but reversed to −0.00152842 on 359 duration-consistent windows from nine tags.**

These overlapping windows come from the 12 previously studied Azores tags. Follow-up in the same dive is required. A reported buzz marks a possible attempt. No inference of successful capture or communication. The strict check changes which dives remain. One tag has one forecast there. The primary calibration gap rose from 0.06344 to 0.06774. Keep the feature out pending replication.

Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3929#issuecomment-8122865250), keeping the final nine tags gives −0.000323 on ordered windows even before the duration check. Omitting tag 12 from the final nine gives +0.000716. The observed change in sign cannot be assigned to duration alone.

**Next check**

Test independent deployments with recorded start times, feature availability and documented coverage at each segment width.

[S340A](../../SOURCES.md#s340a-azores-dive-segments) · Related work [#621](https://github.com/DenisSergeevitch/whales2human/pull/621) · [#1018](https://github.com/DenisSergeevitch/whales2human/pull/1018) · [#3351](https://github.com/DenisSergeevitch/whales2human/pull/3351) · [#3925](https://github.com/DenisSergeevitch/whales2human/pull/3925)
