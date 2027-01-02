# T-3794 · Replay the moving-source test

[Result](../../theories/failed/moving-bottom.md) · [#3794](https://github.com/DenisSergeevitch/whales2human/pull/3794)
· Performed by: @weals-theater with OpenAI Codex

The [geometry plan](plan.md) preceded the motion scores.
After reading them we committed the [forward test](forward-plan.md).
The [pace check](pace-plan.md) followed the synthetic scores.
All are exploratory. The later plans were committed locally before
their computations. No recorder file was downloaded or reprocessed.

## Repeat

Get only @rskvazh's 561-track table from the pinned public commit.
The [source ledger](../../SOURCES.md#s3794t-disjoint-half-pulse-measurements)
credits the archive teams. The file has 228,537 bytes, SHA-256
`c9de617e962a17c4b174c9cfe163bdad75b2c933015898aa141038c65cc31c46`.
The programs check the uncompressed TSV on read. We used the
GitHub file API and verified blob `79b880238b5a2d2da533c22a452bfc848a78d764`.
This raw-file link is an alternative to that API.

```bash
set -eo pipefail
E=experiments/moving-bottom
D=$(mktemp -d)
F="$D/full-tracks.tsv"
curl -fLsS 'https://raw.githubusercontent.com/rskvazh/whales2human/90d024d76f7b3b361cedeeb68627d0bda4b1a15f/experiments/dual-viewpoint-ipi/full-tracks.tsv' -o "$F"
export OPENBLAS_NUM_THREADS=1
python3 -IB "$E/score.py" "$F" | diff -u "$E/result.txt" -
for step in forward audit pace
do
  python3 -IB "$E/$step.py" "$F" | diff -u "$E/$step.txt" -
done
```

Tested with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. The first
program uses only the standard library. Expect no differences on
the same stack. `--details` after the input to [score.py](score.py)
also gives every matched orientation and bound in metres.
[forward.py](forward.py) synthesizes isolated pulses at 200 kHz,
including all overlapping contributions to each cut.
[pace.py](pace.py) changes the original regular emission schedule
to preserve the tabulated median interval at the receiver.

## A necessary bound independent of the range

For two image distances with focal separation 2R and difference
d, subtract their squares. Solving for the axial distance from
the midpoint gives

$$
G(d,R,r)=\sqrt{d^2/4 + p^2r^2},\quad p=d/\sqrt{4R^2-d^2}.
$$

Here r is horizontal range. The surface, direct-bottom and
surface-bottom differences correspond to axial distances z,
H+h−z and H+h+z, respectively. G increases with d and is
p-Lipschitz in r. The [plan](plan.md) gives both bounds. At
any candidate position with a lower-bounded surface delay, depth
is at least P times range. A direct-bottom reading upper-bounds
that range and the echo-bottom reading lower-bounds it. When the
surface constraint is known only at some third position, the
change in either bottom constraint is bounded by its gradient
norm times distance travelled. Because direct arrival time can
compress by at most a factor 1−V/c, the travel budget uses
VT/(1−V/c). This argument does not estimate true velocity.

For the constructive test move along one horizontal ray. The
five-point median filter retains both end plateaus. The symmetric
delay schedule fixes its median. The speed bound in the plan
follows by differentiating G written as the norm of
(d/2, p r) and using the triangle inequality. Velocity changes
at the plateau boundaries are allowed. Only the designated
summary statistics constrain these constructions.

## Independent numerical route

[audit.py](audit.py) reselects the panel and checks the
inequalities with 42-digit decimal arithmetic. It recovers the
endpoint ranges by subtracting the squared path lengths directly.
Given surface excess w and bottom excess a in metres, the
unreflected length under direct (+) or surface (−) reading is

$$
\frac{4hH(H+h)-Ha^2-hw^2}{2(Ha\mathbin{\pm}hw)}.
$$

For the surface reading subtract w to obtain the direct length D,
then z = w(2D+w)/(4H). This calculation agrees with the bisections.
The second implementation also checks 400 generated motion paths
in two orientations. No bound excluded a planted path supplied
with its full delay range.

For a cut with an isolated pulse and one copy with amplitude ratio
b and lag t the power multiplier is
$1+b^2+2b\cos(2\pi ft)$. The verifier checks that the chosen
synthetic cuts contain complete pulses in the flat taper, builds
the Ricker spectrum by a cosine sum and uses this interference
formula instead of sampling and cutting a time series. It reproduces
the [lags, qualities and selected outcomes](audit.txt) in
[forward.txt](forward.txt). This verifies computation on the same
table and model by a second implementation from the same agent.
It cannot validate the assumed paths or any original waveform.
