# The magnetic channel alone leaves a rotating source possible at the marks

[T-3495](../../theories/current/attached-source.md) · @alitsvin with Codex · [#3796](https://github.com/DenisSergeevitch/whales2human/pull/3796) · 27 December 2026

The [motion exclusion](rigid.md) uses exact rotations inferred from both acceleration and magnetism. We found **no independent attitude calibration** for that assumption. In the [audited double deployments](paired.md) the two Norwegian pairs lack sampled orientation in the available tables. Ten inspected Dominica deployments supply rotations without a documented same-wearer pair. No Norwegian error estimate was transferred to Dominica.

Across the original 70 marks on 31 March 2015 the [angle between the two sensor axes](dip.md) spans 8.827°. Under a model of two fixed world fields, at least one measured direction would need a correction of at least 2.206° at some mark. Dynamic acceleration can itself change the angle. This bound does **not** measure attitude error and cannot be substituted for the earlier 0.709° orientation threshold.

## Remove the gravity assumption

A constant field gives only one scalar projection of the offset. We tested the raw magnetic axis M and the published body-frame Mw separately. Both use the same tag. The [prediction](magnetic-plan.md) that nearest M would still exclude all directions at 4 m/s² failed.

* [Halfspace intersection](magnetic.py) admits unit directions for all six sampling and frame choices at both caps and in all omissions. The [largest vertex norms](magnetic.csv) exceed one even with the artificial coordinate box. [Independent matrix checks](maggram.md) give no exclusion. A [direct nominal calculation](magcheck.md) passes even for +x at all 68 triples in both frames.
* Passing each triple separately could hide incompatible velocities. In a [post hoc test](magspline-plan.md) we [constructed](magspline.py) one scalar cubic spline per variant spanning all marks. All six satisfy the projection, speed and acceleration bounds. The largest acceleration observed across those examples was below 3.775 m/s².
* A [further construction](magarc-plan.md) lifts interpolated readings to a five-metre vector rotating in a plane. Its projection along the assumed field matches all 70 values at nominal gaps. The [search](magarc.py) found the following conservative upper bounds. It found no such arc for either nearest-sample variant among 4,097 directions. Failure of that restricted search leaves those cases unresolved.

| Field | Sampling | Speed (m/s) | Acceleration (m/s²) |
|---|---|---:|---:|
| M | Arrival | 0.669 | 3.431 |
| M | Estimated emission | 0.666 | 3.479 |
| Mw | Arrival | 1.040 | 3.868 |
| Mw | Estimated emission | 1.036 | 3.860 |

Only the magnetic readings at the selected marks constrain these curves. They impose neither the intervening readings nor absolute receiver motion, pressure or arrival geometry. This is a counterexample to exclusion from one sensor projection. It does not establish a trajectory for the encounter, identify a whale or change the original world-fixed construction.

## Replay

Use the [original inputs and environment](README.md#replay). The calibration audit also uses pyreadr 0.5.9, Wensveen et al. [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) and Marques and the tag teams [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) with [these hashes](../two-tags-one-whale/inputs.sha256). Set N to a directory containing those two files. Set S to the Jacobs et al. S06 v2 directory containing 2014 tags 106a, 114b, 119a and 2015 tags 061b, 078a, 085a, 090a, 091a, 091b. D supplies 090a again and 090b. No original records distributed.

```sh
for check in magnetic maggram magcheck magspline magarc dip
do
  python3 -IB "experiments/body-axis/$check.py" "$D" || exit 1
done
python3 -IB experiments/body-axis/paired.py "$N/Supplementary_data.Rdata" "$N/clall.txt" "$S" "$D"
git diff --exit-code -- experiments/body-axis
```
