# Can the earlier recordings select the S07 key?

T-5018 · Performed by: @weals-theater (with OpenAI Codex)

Follow-up on 29 December 2026. In the [original replay](plan.md)
four of 33 possible sampling states produce the published S07 positions.
They give three maps. Only one reproduces all original scores, including
the five halves. The 2018 rates alone (rounded as published) did not
resolve the ambiguity in a local check. The original recovery gate
therefore fails without further inputs. Report all three possibilities.
This question is exploratory after seeing that failure. No repaired
score or S04 waveform has been inspected in this extension.

**Change only one input.** Obtain the actual pre-S07 sampling pool sizes
from [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky et al. and
the Dominica Sperm Whale Project (20 and 23 May 2018). Input manifest
and reading rules as [T-748](../audio-ipi-plan.md), checkout
[6cf836a0](https://github.com/DenisSergeevitch/whales2human/tree/6cf836a0a6c264a38bd74a035e24f185d0324cce/experiments).
Check all 30 first worksheets against [the launch files](../inputs.sha256)
and [sensor shapes](../sensor-shape.sha256). Read rows exactly as
[caller_audio.read_s04](../caller_audio.py#L76-L92). Expect 847 views
including 604 binary labels, 329 wearer and 275 other. Skip empty
Focal because T-748 excludes them before sampling. For the remaining
22 recordings check corresponding mono 60 kHz FLACs against the
[two](../may-audio.sha256) [manifests](../sensor-shape.sha256).
Use channel one at each listed time and the size and single IPI
column from the worksheet. Keep both confidence levels. Use exactly
the same estimator, unsigned differences, strata, sampling order and
two seeds as in [the primary replay](plan.md). Do not collapse
overlapping views, as the goal here is to reconstruct the sampling
procedure. No S04 human readings are needed or inferred. Same spent
encounters as T-748, no independent biological replication.

Require the resulting S07 map to be one of the three and to pass every
original numerical gate. Verify by replaying the combined sampler
of [T-748](../audio_ipi_audit.py#L95-L130) with both sets of observations.
Report proximity to size boundaries in S04. Try omitting each of the
22 labelled files, always checking for the correct S07 positions
and key, without changing the main choice. A different complete map
or a failed gate leaves transfer unresolved. If all checks on the full
inputs pass, resume [the transfer test](plan.md) with that key.
For the other maps give only conditional changes against their own
baselines, separate from the primary decision. The negative control
tests sensitivity to missing sampling inputs. Agreement with a reading
is not ground truth about pulse spacing.
