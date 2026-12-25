# Plan addendum · Are near-coincident "other" codas echoes or mislabelled wearer codas?

Frozen before any IPI or gap comparison was computed for these codas. Part of [T-124](../theories/current/reply-gap.md). That result's main caveat: 446 non-focal codas start within 0.5 s of a wearer coda's start. If they are reflections or the wearer's own codas labelled as another whale, they inflate the overlaps and deepen the dip.

## Test

- **Data.** [S19A](../SOURCES.md#s19a-retagged-deployment). Wearer codas (W) and other codas (O) exactly as in #124 (voice-checked W, `Focal == 0` for O).
- **Near group.** O codas whose start lies within 0.5 s of the start of a W coda on the same tag (either order).
- **Far group.** All other O codas on tags with a signature.

**Measures:**

1. **Same voice.** Share of O codas with IPI within 0.10 ms of the wearer's single-credit signature.
2. **Copied gaps.** Share of near O codas with the same click count as their nearest W coda and every gap within 2 ms of it, as a reflection would produce. The W01 duplicate rule uses the same threshold.

**Decision:**

- **Echo or mislabel explanation supported:** the near group's same-voice share is at least twice the far group's (Fisher exact test, one-sided p < 0.05), **or** at least 25 % of near codas copy their W coda's gaps.
- **Rejected:** the same-voice share is not higher (p ≥ 0.05) **and** under 10 % copy the gaps.
- **Inconclusive:** anything else.

**Sensitivity.** If supported, rerun #124's primary analysis without the near O codas that are same-voice or gap-copies. Report the turn O/E in both directions; the verdict rule is unchanged.

## Already seen

- #124's reviewers counted 446 near codas, and that removing all of them gives O/E 0.67 and 0.70.
- One reviewer reported that 41 % of the 116 pairs within 0.1 s share a coda type.
- No IPI or gap comparison has been computed for the near group.
