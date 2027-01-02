# Do two cuts of the same Blake starts give the same slow-ending classification?

T-5738 · [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738) · [Related work](../../theories/current/endings.md) · @weals-theater with OpenAI Codex · 2027-01-02

## Design

[The matched-length comparison](https://github.com/DenisSergeevitch/whales2human/pull/5972) contrasts two sets of calls at Blake. Here I compare two readings of the same starts, asking whether long slow endings survive a new boundary decision. One extra click could change both the count gate and the tail shape.

Take all rows of [the overlap list](../coda-new-places/also-in-the-project.csv) marked project_list T-3312, and [the earlier list](../caller-place/calls.csv). Match if recorder agrees, recording with the AMARnnn. prefix removed agrees and first marks differ by ≤5 ms (50 units of 0.1 ms, allowing rounding while much shorter than a typical interval). Use start_s and the first number of times respectively, with no offset. Keep only mutually unique matches. Use nClicks−1 printed intervals for the catalogue and all consecutive differences of times for T-3312, in 0.1 ms units.

Score pairs with either reading of 7–10 clicks. A reading outside 7–10 fails the label. Apply the executable [T-5738 rule](../coda-new-places/rhythms.py) to the others. Use all but the last two intervals for median m. Require natural log range excluding the final three gaps <0.3, final ≥1.5m, penultimate ≥1.1m, final > penultimate >0.97 times third-last. Use exact decimal comparisons except the log range. Count both yes, only catalogue, only earlier and neither. Predict at least 90% intersection over union of positive labels overall and after deleting each block of consecutive matched UTC dates, a tolerance of one disputed label in ten positives. No positives or fewer than three scored blocks leave the check unresolved. Report changes in click counts and maximum shift of the final mark relative to start. This checks the label's repeatability conditional on recognizable first marks. It cannot assess missed calls.

Exploratory audit. The [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) data (ADEON team, see linked terms) at Blake Escarpment were used in T-3312 and T-5738. The same recordings on both sides are deliberate. I inspected published totals, rules, headers and sample rows. No training, independent sample, assigned recipient or behavior horizon. Inherit each list’s path screening. Background noise, hum and nearby emitters can change picks. Only timestamps enter, no direction or depth. Dates are taken from T-5738. No new source data or progress claim. SHA-256 below.

- `experiments/coda-new-places/also-in-the-project.csv` · `c1304f83691f0ab99170f50ab487ecaaccbe71da62662a042d65e4d8830b9d6b`
- `experiments/caller-place/calls.csv` · `8808946a1dfa7e581f461450684c252a71b22a1aae9f757e67430b892c3c0a62`

## Provenance and scope

Reuses the ADEON team’s Blake recordings via @Tenischev’s `also-in-the-project.csv` and @lemonleks’s `caller-place/calls.csv` to compare repeated boundaries. See [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) for original credit and terms. The source revision is [`83d5a51041`](https://github.com/DenisSergeevitch/whales2human/commit/83d5a51041ea7833dcaa172b656c794e1a9f8be0). This is an exploratory audit of derived results. All overlapping views stay in development. No new encounters are reserved and no absence of listener response will be inferred.

Run from the repository root with `python3 -I experiments/blake-recut/run.py`.
