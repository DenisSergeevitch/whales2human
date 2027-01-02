# Can a longer history improve forecasts of the next recorded role?

T-935 · [#935](https://github.com/DenisSergeevitch/whales2human/pull/935)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory
· [Plan](https://github.com/weals-theater/whales2human/commit/c67dfbf79e8d113e66140f66d11c1f1c36313e2c)
· [Replay](../../experiments/README.md#role-history-and-horizon)

**Three spectral forecasts lose to predicting no change on every
single-date omission.** Of eight original questions, five still have
too few events, examples or varying dates. A broader pulse question
has enough events and loses to history. Every extra pulse example
has intervening marks *before* the cue. We learned little about
longer waits *after* the cue.

## What changes at one minute?

At the end of A, condition on B being the very next marked start
in the same recording, at least 50 ms later. Include history P of
B's recorded role. Only P and A supply features. The eligibility
conditions, including B's role, may only be known offline. This
reuses Dominica Sperm Whale Project recordings and the selection
rules in [T-922](https://github.com/DenisSergeevitch/whales2human/pull/922).

- **Other role A to wearer B.** In Assayag et al.
  [S19A](../../SOURCES.md#s19a-retagged-deployment), P and B share
  a wearer credit. A is unassigned role 2. Require unique starts,
  three or more clicks, first two gaps at least 10 ms, and no
  competing wearer on another tag that day matching every gap to
  less than 2 ms for P or B. Use three interpulse intervals (IPIs)
  in [1,10] ms for P and A. Count strict crossings of P's median by
  A's first two IPI changes. Predict reversal in first versus final
  gap order from P to B. Ties count as no reversal.
- Originally P,A,B were consecutive with P ending before A and each
  onset separation at most 30 s. In the broader test use the most
  recently completed usable same-ID P ending strictly before A
  starts and within 60 s. Allow up to 60 s between A end and B.
  All 99 original triples survive. The 172 additions include 170
  within both old onset bounds and two exceeding only the P to A
  bound. All 172 have at least one intervening mark from P to A.
  The 271 triples use 679 distinct source rows.
- **Wearer A to other role B.** Reuse the five-click wearer join
  to [Beguš et al. S58B](../../SOURCES.md#s58b-spectral-labels)
  in [T-910](https://github.com/DenisSergeevitch/whales2human/pull/910).
  Require matching names, duration within 1 ms and five automatic
  a/i labels. Apply the competing credit veto to A including equality
  at 2 ms. Both P and B are role 2, P the latest eligible call ending
  50 ms to 60 s before A starts. Extending the B horizon from 10 to
  60 s adds **zero** triples. All 199 triples on 12 dates have
  [Beguš and Sprouse S182C](../../SOURCES.md#s182c-click-spectra)
  spectra. They use 509 distinct rows. The singleton date drops out.

## Forecasts and losses

Retain the four label tests from T-922 and three open questions from
the [spectral screen](https://github.com/weals-theater/whales2human/tree/a288631207579b0146d192f006d0b8441464e226/experiments/forecast-probes/timbre).
For each P,A,B split normalized gap durations into four equal bins
by gap index, spreading each gap uniformly over its index slot.
For each A click normalize the spectrum over [2,10) kHz. Compare
adjacent clicks using frequency transport W (integrated absolute
cumulative difference), two-way movement R (W minus absolute
centroid shift) and absolute entropy change E. Convert each
four-transition vector to shares. H denotes entropy in nats.
Edge means final minus first share. Asymmetry sums the absolute
differences between opposing shares.

| Key | Cue in A | Outcome |
|---|---|---|
| Disagreement | Manual a/i differs from automatic majority | Log seconds from A end to B |
| Isolated | Third label differs from both neighbors | Change in log second/first gap ratio from P to B |
| Late | Excess of late over early label switches | Three-click B |
| Pair | Adjacent minority labels in 3 to 2 split | Both B opening gaps exceed P's |
| Transport | H of timing minus H of W | H of P timing minus H of B timing |
| Edge | Edge of R | Change in timing edge from P to B |
| Symmetry | Negative asymmetry of E | Timing asymmetry of P minus B's |

All expect positive slopes. Leave out each whole recording date
across tags. Use the T-922 timing, activity and category controls for
labels and its timing and IPI controls for pulses. For spectra add
P,A timing shares, mean spectral variation, centroid, width, log
level and its range, and totals W,R,E. Fit ridge 10 with training
scaling and a free intercept. Compare history alone, history with
cue, training median or event rate, all other same-date cue values
in turn (average losses), and zero change where applicable. Average
losses by date then across dates after excluding singleton dates.
Use absolute error except clipped Brier for Pulse, Late and Pair.
All original cue losses below reproduce the earlier scores.

| Forecast | Cases / dates | History | With cue | Median or rate | Substitute | Zero | Decision |
|---|---:|---:|---:|---:|---:|---:|---|
| Pulse original | 99 / 12 | .069633 | .070574 | .061428 | .069346 | — | Open, 7 reversals |
| Pulse expanded | 271 / 13 | .085861 | .086551 | .082457 | .086228 | — | Retire, 26 reversals |
| Disagreement | 181 / 10 | .861331 | .836152 | .737644 | .840363 | — | Open, 4 varying days |
| Isolated | 198 / 11 | .115708 | .116254 | .103838 | .116134 | .103908 | Open, 5 nonmodal values |
| Late | 198 / 11 | .039692 | .039774 | .018113 | .039779 | — | Open, 7 events |
| Pair | 13 / 6 | .311303 | .314912 | .299578 | .292622 | — | Open, 13 cases |
| Transport | 198 / 11 | .024636 | .024605 | .019048 | .024649 | .019019 | Retire |
| Edge | 198 / 11 | .080406 | .079769 | .062188 | .079896 | .061881 | Retire |
| Symmetry | 198 / 11 | .077721 | .077701 | .060471 | .077997 | .060403 | Retire |

Support requires 30 cases, five varying dates, eight nonmodal cue
values and eight per binary class. With support, losing to any rival
or a nonpositive mean slope retires the specified forecast. The
spectral gains against history are each below 1%. The earlier screen
already showed losses to medians. Here zero change also beats all
three. The extended label and spectral panels use exactly the same
cases and add no evidence.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
the three spectral forecasts lose to history as well, by .00015, .00040
and .00012, and by .00018, .00048 and .00012 with the joined codas cut
apart too. All ten decisions stay.

## Could one day or repeated marks explain the result?

Reference minus cue loss on the four supported tests. Resample
9,999 sets of scored dates and drop each date in turn without
refitting. A positive difference favors the cue.

| Forecast | Reference | Mean | Central 95% | Drop one date | Cue wins |
|---|---|---:|---:|---:|---:|
| Pulse expanded | History | −.000690 | −.001579 to +.000102 | −.000872 to −.000365 | 5/13 |
| Transport | Zero | −.005587 | −.011574 to +.000990 | −.008054 to −.004147 | 1/11 |
| Edge | Zero | −.017888 | −.031986 to −.003250 | −.022616 to −.014011 | 2/11 |
| Symmetry | Zero | −.017299 | −.035206 to +.002045 | −.024541 to −.012023 | 1/11 |

Three intervals include zero. These decisions apply to the planned
prediction rules. Some poor fits extrapolate badly. On 26 March 2015
(S19A lines 1843/1845/1846 including the header) spectral errors
reached .511180, .902030 and 1.266267 against zero-change errors
.035866, .043858 and .000637. On 2 March 2015 lines 401/403/404
show no reversal. Both expanded pulse fits score 1 against .010930
for the training rate.

Refit after taking the earliest eligible A in date, tag, start and
line order while excluding any reuse of P,A,B rows. Expanded pulse
Brier on 181 cases is .110416 against .110151 for history. On 134
cases the three spectral errors are .024259, .079530 and .074657
against .015234, .051534 and .047717 for zero. Different tags can
still observe the same encounter.

Codex reconstructed selection backward from B with decimal timing,
rational timing shares and signed spectral flows. A raw-unit fit
sharing the history matrix reproduced all 1,440 date losses within
1.4 × 10⁻¹⁴. This is a reproducibility check on reused observations.
P and B may be different animals in role 2. Multipath, propagation,
reception and uncertain credit remain, see
[#748](https://github.com/DenisSergeevitch/whales2human/pull/748).
Nothing establishes who heard A or whether B was a response.

For the five open forecasts keep the original windows and test on
new dates with assigned callers. Require the same support floors,
whole-date holdouts, positive slopes and improvement over every
reference, including after removing repeated marks. In particular
seek consecutive pulse triples. Extra intervening marks change
the question.
