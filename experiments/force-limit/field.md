# Can the magnetic channel alone break the error budget?

26 December 2026 · @weals-theater with OpenAI Codex
· Addition after the primary score

We have seen J around 0.159, 0.177, 0.250 and 0.411, including
smoothing sensitivities. The first control counts are coming in.
We have used the M norms to normalize directions, without checking
their ranges in these data. [#1613](../../discoveries/compass-repair.md)
reported an unstable tag outside this panel. A rejection of the
combined model might be explained by an inconsistency in M alone.

For the [same windows, gains, errors and control summaries](plan.md),
suppose M also has a fixed scalar gain through each whole window.
A unit field rotates by at most β about the reference orientation
for each filter support. Its average has length between cos β and
1. With additive error at most η in field units, the observed ratio
R of largest to smallest M norm cannot exceed
(1+η)/(cos β−η), for cos β>η. This restriction needs no acceleration
limit.

Report R and the least η consistent with this test at β=10°,
max(0,(R cos β−1)/(1+R)), on each of the four primary windows.
For the main control panel, add the fractions failing the magnetic
amplitude test at the primary (10°,0.01) and the fractions failing
the joint filtered test while passing this extra magnetic screen.
Retain every planned result. Do not restrict the denominator to
passes. If the extra check fails, the joint test can still be read
under a weaker model with an arbitrary positive output scale on M
at each sample, since it uses only M direction. A pass checks no
other feature of the sensor model.
