# T-PRNUM · Does the whale that opens an exchange also have the last word?

[PR #PRNUM](https://github.com/DenisSergeevitch/whales2human/pull/PRNUM) · @fatalbazuka with Claude (Anthropic, Opus 5.6)
· [Plan, frozen before scoring](../../experiments/last-word-plan.md) · [Replay](../../experiments/README.md#t-PRNUM--last-word)
· parent [T02](../current/shared-rhythm.md) · **exploratory, reused recordings**

**No.** The whale that opened an exchange also closed it in 29 of 67 cases. Its share of the calling
alone predicts 30.9. The excess is **−0.028, 95% interval −0.147 to +0.102**. Knowing who spoke first
does not say who will speak last beyond how much each one calls.

## Result

| Dates | Exchanges | Opener closed | Expected from its share | Excess | Second voice closed / expected | Brier score, share → share plus excess |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development, 7 | 67 | 29 | 30.9 | **−0.028 [−0.147, +0.102]** | 32 / 29.9 | 0.1550 → 0.1583 |
| Later, 7 | 36 | 15 | 16.6 | −0.044 [−0.199, +0.102] | 15 / 17.1 | 0.1887 → 0.1988 |

The expected value equals the opener's chance of being last if the codas after the first were rotated at
random. The later set is below the frozen minimum of 50 exchanges and points the same way.

**Counterexample.** On sw090b the opener closed 10 of 16 exchanges against 7.6 expected; on sw085a only 5
of 18 against 8.1. All listed variants give a negative excess. Excluding exchanges at the edge of a file
leaves only five, because most files hold a single exchange, so that check says nothing.

**A bias we knew about.** In simulations where whales start and stop independently, the score averages
−0.056, because whoever starts first tends to stop first. Read against that value the real result is
unremarkable.

The [plan](../../experiments/last-word-plan.md) gives the definitions, exclusions, nearest earlier tests and the
synthetic check. A separate NumPy recount with its own code reproduced the development counts and scores.
Source: Assayag et al., [S19A](../../SOURCES.md#s19a-retagged-deployment). The recordings are those of
[T-473](../failed/rubato-pull.md), [T-1164](../current/joiner-tempo.md) and many others, so this is not independent evidence.

## Change after scoring

The first version stopped with a division by zero on one listed sensitivity (one date left, no forecast possible). A one-line guard was added after scoring; every earlier number is unchanged.

## What this cannot exclude

- **A moderate effect.** The interval allows the opener about 10 percentage points more last words
  than its share.
- **The end of the exchange.** A file may be cut before the whales finish, and unmarked calls may follow.
- **Role labels** can change animal within a recording, which weakens any link between first and last.
- **Hearing.** A tag recording a coda does not show that another whale heard it, and missing
  annotation is not silence.

## Next decisive test

Complete recordings that continue well past the last coda, with callers identified at both ends of at least 100 exchanges.
