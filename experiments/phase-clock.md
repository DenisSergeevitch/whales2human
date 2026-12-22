# T02 · Two clocks and one return

[Question and limitations](../theories/current/phase-clock.md) ·
[Plan](phase-clock-plan.md) · [Reader](phase_clock_roster.py) ·
[Power calculation](phase_clock_power.py)

Use the [S19A table](../SOURCES.md#s19a-retagged-deployment) by Assayag,
Gero, Paradise and Diamant from Dominica Sperm Whale Project recordings.
The seven dates were previously studied. The 392 nonwearer onsets
lose 53 first occurrences, 46 to interval or mark requirements, 87
to history or follow-up, 34 to intervening starts and 14 to ambiguity,
in that order. Of 158 decisions, 52 in 16 recording sections have
both clocks. Of the 106 missing A clocks, 105 lack two recent A starts
and one has an out-of-range period. A second forecast on a recording is not an independent
encounter. The independent experiment below fixes these histories
and draws a new response separately for each.

Each cell gives the number with both clocks divided by the number retained under that schedule.

| Date and tag | Original | Delay 100 ms | Disjoint |
|---|---:|---:|---:|
| 2015-04-01 · 091b | 9 / 26 | 8 / 26 | 5 / 17 |
| 2015-04-07 · 097a | 4 / 12 | 5 / 13 | 2 / 7 |
| 2015-04-10 · 100b | 13 / 49 | 13 / 49 | 12 / 31 |
| 2016-04-12 · 103a | 9 / 35 | 9 / 35 | 5 / 21 |
| 2016-04-24 · 115b | 4 / 22 | 4 / 22 | 3 / 12 |
| 2016-05-12 · 133a | 5 / 6 | 5 / 6 | 4 / 5 |
| 2016-05-13 · 134a | 8 / 8 | 8 / 8 | 5 / 5 |
| Total | 52 / 158 | 52 / 159 | 36 / 98 |

## Selection

A is the wearer (Focal 1, Whale 1). B is a nonwearer role local to a tag and recording section. For consecutive B starts 1.5 to 8 seconds apart, set the observation cutoff C to B’s second click plus 100 ms. Require no other start after B’s onset through C. The decision T is C, or C plus 100 ms in the delayed replay. New starts in the delay cannot supply either clock.

Require at least ten seconds of section history, the earlier B start at or after T−10 seconds, and a section mark at or beyond T+6 seconds. For the disjoint replay, keep the earliest eligible decision per tag, then the earliest at least six seconds after the last retained one. **Thin before requiring A’s clock.** Use A’s two most recent starts in (T−10 s, C] if their interval is 1.5 to 8 seconds inclusive. Both clock ages run from the respective latest starts to T. All decisions use integer nanoseconds with onset and each interval rounded separately, ties to even.

Exclude any ambiguous row intersecting [T−10 s,T+6 s], including unknown roles, incomplete marks, tied starts and two dispute screens. Within one tag flag exact shared marks involving A. Across views on the same deployment day flag wearer rows of the same length if every corresponding interval differs by strictly less than 2 ms. The full 3,933-row, 23-view file has 10 and 109 flagged rows respectively. No selected view needs release truncation or a section repair.

Coverage and dispute checks use the archive retrospectively. They cannot establish continuous detection, identity, hearing or independence. Schedules reuse recordings and cannot be added as independent evidence.

## One forecast

For one frozen history let $P$ be the period to preserve, $Q$ the
other period and $a$ the age of the last start on that other clock at
the decision. To favor B, preserve A. The target in both directions
is time from the decision to the first marked A start.

Let $F$ be any law on waits in (0, 6] seconds and a separate no-start outcome. It may have atoms, gaps or a continuous part. Write $t=r+jP$ with $0<r\le P$ and integer $j\ge0$. Preserving phase on the period-$P$ clock means preserving the distribution of $r$. Changing the phase origin simply relabels the classes.

For the other clock set $h(t)=\cos(2\pi(t+a)/Q)$. Within each phase, multiply the original probabilities by $\exp(bh(t)+\lambda t)$ and normalize there to get $G$. No-start probability stays fixed. Use **one** slope per forecast to preserve mean wait among starts. The two laws have the same support. The bound requires this specific relation between them.

If no start is possible or almost every phase has just one supported wait, nothing changes. Otherwise the mean increases continuously with the slope. For $\lambda>|b|2\pi/Q$ the multiplier increases with time in every class, and for $\lambda<-|b|2\pi/Q$ it decreases. This brackets the original mean.

## Short proof

Choose any constant $c$ for this forecast. Let $R$ bound the range of $h-cj$ within **every** phase. Subtract the minimum in each class to obtain a function $f$ in $[0,R]$. Set it to zero on no start. Phase-only terms cancel between expectations. So does $j$ because $j=(t-r)/P$ and both phase and mean are preserved. For total variation distance $V$, the log density ratio therefore gives

$$
D(G\Vert F)+D(F\Vert G)=(E_G-E_F)\log(dG/dF)=b(E_G-E_F)f\le |b|RV .
$$

By data processing the reverse divergence is at least $2V^2$. Reduce to the event where $dF/dG>1$. Its probabilities differ by $V$, and binary divergence in its first argument has curvature at least four and minimum zero at equality. Thus

$$
D(G\Vert F)\le |b|RV-2V^2\le b^2R^2/8 .
$$

Matching the overall mean allows one common $c$. Allowing arbitrary phase-specific slopes would require matching each phase’s mean. Without mean matching the proof still applies to the pure cosine tilt with $\lambda=c=0$.

## From geometry to power

For each positive integer $k$ with $kP<6$, enclose $h(t+kP)-h(t)$ on $[0,6-kP]$ in $[L_k,U_k]$. Including zero is conservative. A radius $R$ works if all intervals $[(U_k-R)/k,(L_k+R)/k]$ share a point $c$. With no pairs take $R=0$. For **any** phases the cosine difference identity gives $R=\max_k 2|\sin(\pi kP/Q)|$ with $c=0$.

Sum the bounds in nats for independent draws. A randomized decision reduces the data to one bit. By data processing, 80% power at size 5% requires at least $0.8\log16+0.2\log(4/19)>1.90644$ nats. The limits below round upward. Both directions forecast the wearer’s first start.

| Adjust toward | Preserve | Fixed phases, optimized slope | Any phases |
|---|---|---:|---:|
| Other voice B | Wearer A | 0.525112 | 1.242345 |
| Wearer A | Other voice B | 0.364238 | 0.697232 |

Here b = 0.5. Each direction compares its adjusted law against its
own unchanged baseline. The table does not compare the two adjusted
laws directly.

## Numerical checks

The test has false-positive probability at most .05 under the product
of the unchanged laws. Power is its rejection probability under the
product of the changed laws. The upper bound applies to each such
pair of laws. The synthetic calculation fixes the histories even when
observed windows overlap. Dependence could change the result.

For these periods only $k=1$ can contribute. With no available pair
use zero. Replacing the sine magnitude by the smaller of one and
$22/7$ times the distance of $P/Q$ to the nearest integer gives
a short rational check. It bounds the original sums by 1.413994
and 0.813861 nats. Both already fall below 1.90644. This check is
unaffected by the choice of baseline or phase offsets.

Could the choice of tag decide the result? In a post hoc sensitivity,
allow 091a, 100a and 133b in place of the original views on their
dates. Apply the same rules using the recorded spans and choose the
larger simple bound independently on each date. The totals toward B
and toward A are at most 1.638673 and 0.951037 nats. The maximum over both
directions and all three schedules is at most 1.650097 nats. No dates or schedules are
pooled.

For sharper bounds the script evaluates endpoints and stationary
points with rational time arguments. It bounds cosine by a degree-28
Taylor expansion on $[0,\pi]$, accounting for the remainder,
rounding and error in $\pi$. It uses a lower bound for binary
divergence from a series for the logarithm with a geometric remainder
to certify each power ceiling. A separate local check using adaptive
linear interpolation and a second derivative error bound agreed
on all six results to the reported precision. The short proof above
was developed after the initial calculation.

## Replay

Set DATA to a directory containing S19A/retagged.csv, the unchanged
[retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
The reader checks SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
The analysis repository lists Apache 2.0. No separate table license
was identified. Link only. Use CPython 3.13 with assertions enabled
and no external packages.

```sh
python3.13 -I -B experiments/phase_clock_roster.py --test
python3.13 -I -B experiments/phase_clock_power.py --test
python3.13 -I -B experiments/phase_clock_roster.py "$DATA"
python3.13 -I -B experiments/phase_clock_power.py "$DATA"
```

Expect two passing self-tests, three census lines and six power lines.
In the original B direction, fixed, any-phase and simple rational
ceilings are 388, 629 and 677 per thousand. No manual classification
or parameter fitting is needed.
