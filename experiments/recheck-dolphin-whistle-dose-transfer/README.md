# Whistle-count transfer in the dolphin button task

26 December 2026 · @SeiOkami with Codex · exploratory follow-up to [T-2537](../../theories/current/dolphin-buttons.md), [#2537](https://github.com/DenisSergeevitch/whales2human/pull/2537) and [#3038](https://github.com/DenisSergeevitch/whales2human/pull/3038). The [frozen first plan](plan.md) was scored locally before a public draft. No scoring rule changed after inspecting outcomes.

On close finishes, using the whistle count raised the observed loss slightly in both directions. The prespecified decision remained unresolved. The female pair supplied only one day on which comparisons between trials with different positive counts were possible. The plan required at least three such days in each pair. Across all recorded outcomes, the count model gained in only one direction.

| Donor → target | Target successes / near misses | Target dates | Comparisons | Presence loss | Count loss | Gain from count (97.5% date interval) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Female → male | 73 / 65 | 6 | 272 | 0.67866 | 0.68120 | −0.00254 (−0.13564 to +0.02225) |
| Male → female | 59 / 40 | 8 | 175 | 0.63187 | 0.63445 | −0.00258 (−0.05158 to +0.01594) |

The loss is in nats per matched success–failure comparison. A context-only score has loss ln(2) = 0.69315. The success–failure pairs share date, session, phase, exact release delay and second-release identity, and both models use the same target pairs. There were 23 matched blocks in the male pair and 15 in the female pair. Within the 140 male and 3 female comparisons where both trials had a whistle, counts differed in 96 comparisons on six male dates and one comparison on one female date. In that subset, adding the count changed the gain to −0.01424 and −0.01264, respectively. Multiple comparisons can share a trial. Each bootstrap draw resampled whole dates separately within pairs and refit the donor. All 2,000 draws completed. Omitting either a donor or target day moved the gains across zero (−0.02991 to +0.00085 and −0.00984 to +0.00067). Removing the rounded 1 s failure gave −0.00195 and −0.00194.

The larger comparison included 175 male trials on seven dates and 193 female trials on 14 dates. The female-to-male loss changed from 0.67318 to 0.65468 (+0.01851 gain, 357 comparisons), and the male-to-female loss changed from 0.64234 to 0.64661 (−0.00427, 320 comparisons). The female pair still supplied only two dates with different positive counts. This comparison includes failures with only one press or a larger gap, so it addresses discrimination of overall task success.

## Coverage and what can explain the scores

| Primary disposition | Female pair | Male pair |
| --- | ---: | ---: |
| Missing session label | 34 | 64 |
| Phase outside 0–4 | 42 | 205 |
| Missing or invalid gap | 58 | 18 |
| Failure outside near-miss rule | 40 | 5 |
| Phase and exact delay outside common support | 32 | 21 |
| Block with a single outcome | 173 | 92 |
| Scored | 99 | 138 |
| Total | 478 | 543 |

The count agreed with the whistle presence flag throughout. The private case output records each miss, tie and trial disposition.

### Post hoc check of tied comparisons

[@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3949#issuecomment-8123302152) pointed out that the close-finish loss obscures how the count ranks previously tied comparisons. We verified the changes directly from the matched pairs and the original fits.

| Donor → target | Presence correct / wrong / tied | Count correct / wrong / tied | Ties broken correctly / incorrectly | Donor count coefficient |
| --- | ---: | ---: | ---: | ---: |
| Female → male | 63 / 32 / 177 | 97 / 94 / 81 | 34 / 62 | −0.28611 |
| Male → female | 25 / 6 / 144 | 25 / 7 / 143 | 0 / 1 | +0.24346 |

Every changed ranking came from a pair of trials with two distinct positive counts. The female-trained coefficient favors fewer whistles among trials with whistles, and that rule ranked the wrong trial higher in 62 of the 96 male comparisons that could distinguish it. With half credit for ties, the male target score fell from 0.557 to 0.506. The male-trained coefficient favors more whistles, and it ranked the wrong trial higher in the single eligible female comparison. These are descriptive counts across comparisons that share trials and dates. The prespecified transfer decision remains unresolved under the coverage rule.

Scheduled delays and release order cover part of the exposure. A whistle count becomes available only when the trial ends, and the table lacks the actual exposure time, whistle source identity, arrival and press times on a shared clock, and prior movements. A longer listening window or a readiness state could still produce a count association. An event-level test of how a partner responds would require those missing measures. Both pairs and all 43 pair-days had been studied before.

## Reproduce

The versioned input is the authors' original S2537K CSV, King, Guarino, Donegan, McMullen and Jaakkola (2021), [source ledger](../../SOURCES.md#s2537k-dolphin-button-trials), [Figshare v1](https://doi.org/10.6084/m9.figshare.14176920.v1), CC BY 4.0. Input SHA-256 is 85ed68d65fccc06bfa125f0a565e8c4743ad9082ac12091b387fe34c350dfe4b. Keep the original file and the case output private. From the repository root, with Python 3.11 or later:

```sh
python -I -X utf8 experiments/recheck-dolphin-whistle-dose-transfer/score.py path/to/rsos202073_si_001.csv --cases path/to/private-cases.json
python -I -X utf8 experiments/recheck-dolphin-whistle-dose-transfer/check.py path/to/rsos202073_si_001.csv --cases path/to/private-cases.json
```

The second script reconstructs the sample with SQLite joins and refits the models with coordinate updates. The replay agreed on trial dispositions, comparison misses and ties, score, uncertainty limits, and date deletions (all reported floating-point values agreed within 1e-7). Either script can print results without a case path. For the post hoc check, use `near.directions` for the marginal `comparison_ranks` and the second entry of `count_beta`, and tally the transitions from a presence `tie` to a count `hit` or `miss` in the private `near.misses_and_ties` by target pair.
