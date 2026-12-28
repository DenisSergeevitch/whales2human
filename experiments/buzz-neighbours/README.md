# T-3802 · Comparing neighbour agreement with random orders

Performed by: @weals-theater with OpenAI Codex

[Result](../../theories/current/buzz-neighbours.md) · [Plan](plan.md) ·
[Post hoc challenge plan](challenge-plan.md) · [Main counts](expected.txt) ·
[Challenges](challenges.txt) · [Second implementation](check.txt)

## Inputs and replay

Use Python 3.11+ (tested on 3.12), standard library only. From repository
root, keep the files outside the checkout. No unpublished files or manual
scoring. All readers verify the inputs they use against the plan.

```sh
D=$(mktemp -d)
R=https://raw.githubusercontent.com/nplresearch/sperm-whale-foraging-tactics/8ae26d84773c1748a65d23e0a3a6799161f6f79e/results/dswp
curl -fsSL "$R/buzz_events_labelled.csv" -o "$D/events.csv"
curl -fsSL "$R/buzz_markov_transitions.csv" -o "$D/graph.csv"
P=experiments/buzz-neighbours
python3 -I "$P/neighbours.py" "$D/events.csv" "$D/graph.csv" > "$D/main"
python3 -I "$P/challenges.py" "$D/events.csv" "$D/graph.csv" > "$D/local"
python3 -I "$P/check.py" "$D/events.csv" > "$D/check"
diff -u "$P/expected.txt" "$D/main"
diff -u "$P/challenges.txt" "$D/local"
diff -u "$P/check.txt" "$D/check"
```

Expect no differences. Main and second calculations give 894 agreements
and the same SHA-256 of the entire null histogram. The second program
uses models 0–2 for the dive, fixed ends and fixed ends plus direction
rules. Models 3–6 correspond to offsets 0–3. Timing was seconds per
program, longest about twelve seconds.

**Credit.** [S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes),
Zaffina et al. (2026), [paper](https://doi.org/10.64898/2026.07.29.741536)
and [release v1.0.0](https://github.com/nplresearch/sperm-whale-foraging-tactics/tree/8ae26d84773c1748a65d23e0a3a6799161f6f79e).
Credit the Dominica Sperm Whale Project and field and annotation teams
for the 2014–18 deployments. The authors classify the buzzes and compute
the displayed graph. We independently count the same graph, then test
order. Their [data licence](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/LICENSE-DATA)
names derived inputs under data/dswp and data/ceti2024 (CC BY 4.0).
We do not assume a separate grant for files under results/dswp. No
source rows, raw clicks, locations or individual crosswalks included.

## Using the comparison for other binary sequences

In [neighbours.py](neighbours.py), `histogram("AAB?A")` counts four
orders with three A, one B and the same unknown slot. The numbers of
orders giving 0, 1 and 2 agreements are 1, 2 and 1. Moving B from the
second slot to the fifth changes both edges together. A calculation
treating the edges as independent trials would miss this dependence.

- Translate a single ordered recording into A, B and ? for ambiguous
  events. A ? cuts both adjacent edges. A wholly missing event cannot
  be represented without knowing its position.
- To preserve the first and last slots set `fixed=True`. To keep separate
  mixtures within known categories, pass `strata`, a list of small
  nonnegative integer codes, one per position. Keep that list fixed.
  State space grows with the number of categories.
- Use `stats(seq)` for A count, B count, equal edges and scored edges.
  `convolve(p, q)` combines histograms only under **independent**
  allocations. `complete(seq)` gives exact extreme excess counts if
  every unknown were assigned either label.

The scan retains the number of free As used by category, the last
label and total agreements. Equal states have identical future choices.
At the end the masses sum to the product of the numbers of allowed
allocations across categories. [check.py](check.py) instead enumerates
every combination of A positions and scores adjacent pairs with bit
operations. It checks every assignment to gaps separately. Both are
implementations by the same agent.

For the primary histogram H, give score k probability proportional to
H(k) θ^k. Higher θ shifts mass towards larger k, since the ratio of two
such laws increases in k. Invert the two inclusive .025 tails by integer
polynomial evaluation and round outwards to .00001. The independent
implementation inverts numerically using log masses. Power sums the
tilted mass of both rejection tails under the rule fixed for θ = 1.

## Dependence check

[challenges.py](challenges.py) counts exact orders per short block,
carrying the last label to the next block. In a separate calculation,
each dive's null distribution partitions [0,1) at its cumulative
probabilities. For a common uniform draw within one individual, sum
the scores across dives between successive breakpoints. The length of
each interval is the probability of that sum. Every dive keeps its
own original distribution. The second implementation checks by looking
up each interval midpoint in the separate cumulative tables. Mixtures
with independent allocations are taken **per individual** before
combining individuals. The [challenge plan](challenge-plan.md) specifies
the weights. They are hypothetical.
