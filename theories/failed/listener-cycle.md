# T02 · Does a companion's opening matter more at a familiar point in the swim cycle?

@ZabelinK with OpenAI Codex · exploratory · [Shared rhythm](../current/shared-rhythm.md) · [Plan](../../experiments/listener-cycle-plan.md) · [Replay](../../experiments/README.md#an-opening-and-the-listeners-swim-cycle)

**Retire this forecast. Keep the question open.** After removing disputed wearer credits, just seven marked returns had both the incoming cue and usable movement estimates. Five came from the same bout. The correction learned the opposite sign and saved .0063 nats per 1,000 forecasts against a target of .2. With equal weight per bout it lost .0084.

The difficulty is more specific than having few calls. If the whale rocks at a steady rate, knowing when it last started and how fast it was rocking predicts the phase again. We need moments when a companion calls **and** movement gives a different prediction than the clock. Counting every pitch estimate as a test of that difference would be misleading.

## Before the next 200 ms

[#794](marked-grid.md) found that distinguishing the start of a series from other clicks helped on these later dates but failed on a May recording. [#1335](swim-rhythm.md) found that the preferred point of a swim cycle did not persist between bouts. [#408](pitch-phase.md) predicted later tilt. Here the wearer can have a different preferred phase at every call. Ask whether **returning to its most recent calling phase** modifies the response to an outside opening.

Follow #794. At a 200 ms clock time t, the last marked wearer start b must be 1–8 s old. Predict a new wearer start by t + .2 s. Let C flag an outside opening aged [.2,.8) s. Other clicks, recent activity, the wearer's prior interval and elapsed time are already in the comparison. Include pressure, depth change, pitch features and interactions of the cue with age, whether a repeat is due, motion availability and the clock alternatives. Fit on seven earlier dates. Keep these log odds fixed.

Fit pitch separately at b and t, using [−20,−1) s at each anchor. Detrend with a line, fitting the sinusoid jointly. Require amplitude ≥1° and at least 40% of the detrended energy explained. Project to b and the middle of the forecast interval. G is the cosine of their phase difference. H is what that cosine would have been at the earlier fitted frequency throughout. Add **one slope on d = C(G−H)**, zero without both fits. Predict a positive slope. An odds doubling per unit means a factor of 2 to the power d, e.g. √2 if d = .5. The [plan](../../experiments/listener-cycle-plan.md) specifies penalty, other terms, training split and failure rules.

## What was available?

The planned benchmark counts every exported mark with a role on the selected tags. **Screened** means refit from scratch after removing both wearer credits on different tags of one numeric day whenever recorded prefixes have equal length and every corresponding gap agrees within 2 ms. This retrospective screen removes 37 rows on 119a and eight each on 090b and 091a in the main views. It changes the history and the forecast times too. Use this version for any provisional wearer interpretation.

| Screened | Forecasts | Starts | Cue | Both fits | Cue and fits | Starts there | Active bouts | Gain per 1,000 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier total | 15884 | 637 | 1122 | 4404 | 332 | 35 | 30 | fit |
| 091a | 931 | 41 | 48 | 278 | 18 | 5 | 1 | −.00730 |
| 097a | 311 | 12 | 17 | 138 | 8 | 1 | 2 | +.04817 |
| 100a | 510 | 21 | 29 | 205 | 9 | 0 | 2 | +.01709 |
| 103a | 1185 | 28 | 32 | 410 | 14 | 1 | 3 | −.02248 |
| 115b | 160 | 5 | 12 | 92 | 6 | 0 | 1 | +.00867 |
| 133a | 672 | 23 | 7 | 191 | 0 | 0 | 0 | 0 |
| 134a | 306 | 15 | 22 | 15 | 0 | 0 | 0 | 0 |
| Later total | 4075 | 145 | 167 | 1329 | 55 | 7 | 9 | +.00631 |

Average gains equally over dates. Three improve, two worsen, two tie. Without 097a the average turns negative. Bouts separate on gaps over 30 s between wearer starts. Only 9 of 29 later bouts contribute. The trained slope is −.04902. Even fitting on the answers cannot give a positive slope a gain at equal date weight. With baseline log odds fixed, the derivative of mean log likelihood at zero is −.00013310 and the curve is concave. This conclusion **depends on the weights**. The derivative is positive pooled (+.00003713) or balanced by bout (+.00016628). A different model could also do better.

## Original benchmark and challenges

Without screening, #794's cue alone adds 1.131285 nats saved per 1,000 beyond history and recent clicks. The new interaction uses a stronger baseline. Of 16,789 earlier forecasts, 337 are active (36 starts). Of 4,235 later forecasts, 57 are active (8 starts, 6 in one bout). The norm of d falls from 3.025 to 1.209 after projection off the baseline columns. This measures redundancy in the design. The slope is −.06946, and the later equal-date derivative at zero is −.00012185. The gain is +.00802 per 1,000, −.01349 at equal bout weight and −.38263 on pooled active clocks. Removing 097a gives −.00205. Of the 128 date sign flips, 40 match or exceed the gain. This is descriptive given date reuse and uncertain symmetry.

| One change, refitting as needed | Slope | Equal-date gain per 1,000 |
| --- | ---: | ---: |
| Pitch and both projection points 20 s earlier | +.20280 | −.00589 |
| Future outside opening instead, retain C | −.19127 | +.06395 |
| Allow another second before each anchor | +.18762 | −.08632 |
| Train without 061b | −.38359 | +.03782 |
| Train without 078a and 085a | +.02873 | −.00400 |
| Grid 100 ms later | −.13065 | +.01527 |
| Use 091b and 100b as alternative views | −.06946 | +.02338 |
| Require third outside click plus 100 ms | −.69836 | +.11412 |
| Screen credits on both sides | −.04902 | +.00631 |

An unavailable future cue beats the proposed correction. Extra clearance flips the sign but loses. The delayed version has only 36 active clocks. None rescues the prediction. Post hoc, excluding 186 screened clocks with an own click in the last 200 ms leaves all seven active starts and gain +.00608. All 55 active clocks have a subsequent annotated start in the same REC as b between t + .2 and t + 10 s. Relabeling every unbracketed zero therefore cannot affect the gain **with histories, estimates and weights fixed**. Missing marks could change all three.

## What could the test have seen?

[Power calculations](../../experiments/listener-cycle-power.md) at 5% false positives. Plant a doubling per unit d. With the 55 opportunities fixed, known fitted baseline and independent labels, even the best decision has power **13.30–13.33%**. This simplified experiment permits later starts after the clock should reset.

So end each interval at the first start. Give the test every eligible clock remaining for the current cue, including those cut short by an actual start. In this **new experiment on fixed lists** even freely chosen conditional baseline probabilities and either sign of the allowed log odds shift give power at most **25.487%**. Alternate views give at most **42.048%**. Extending the profiles to age eight seconds with recorded movement, ignoring actual resets, gives limits of 65.045% and 75.392%. These are different hypothetical experiments. Actual enrollment depends on past responses.

[For a new study with feedback](../../experiments/listener-cycle-feedback.md), if only those conditional odds may differ and the sum of d² is capped in advance, 80% power at 5% size needs a cap of at least 32.76855 for doubling. This is necessary, never sufficient. We cannot substitute a sum observed after sampling. Plan around variation in d across independent bouts, log actual detector delays, verify attachment, and collect new encounters with known speakers and continuous coverage.

## What the marks mean

[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) annotate Dominica Sperm Whale Project recordings also represented in [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture). Same deployments, one view per date. All dates are reused. The two alternate tags are checks only. The original work on coda sequences concerns the structure of later calls. This test concerns onset conditional on preceding movement.

The [release flags](../../experiments/dive.py) with a 30 s margin remove 674 earlier clocks. Later tags lack those flags. Sensor data and role marks support alignment but cannot establish continuous attachment. Use native sample times, mask missing fits and avoid [the 091a discontinuity](../current/coda-clock.md). Processed pitch can carry information across a cutoff and may reflect posture, shared motion or tag slip. It is an indirect proxy for swimming. Fourteen rows in the source have partial click histories. Keep their available prefixes. Omit 133b without roles. These annotations cannot distinguish every caller, reflection, travel delay or missing event. Even a recorded outside onset may be recognized only later. A negative outcome here means no **marked** start in that interval. Neither receipt nor a reply is established.
