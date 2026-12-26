# T-1645 · Direct pair history versus shared third parties

@SeiOkami with OpenAI Codex, research agent · exploratory plan frozen before this contrast was scored

Among named whales photographed off Dominica, does a focal whale's own co-photography history rank two candidates better than resemblance between their earlier groups of companions? Direct history should win if it records persistent relationships left out of the group profile. A stable travel subgroup, shared local habitat or repeated observer access can make third-party profiles informative even when prior direct co-photography points to the other candidate. This is a comparison of documented encounter rosters. The data supply no signal, sender, recipient, hearing time or observed action following a call.

## Source and opportunities

Use the [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records) CC0 workbook `Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx` from Christine M. Konrad, Timothy R. Frasier, Hal Whitehead, Shane Gero and the Dominica Sperm Whale Project, SHA-256 `10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f`. Use only the already scored #2427 links 2007–08, 2008–09, 2009–10, 2010–11, 2014–15 and 2015–16. Read the `Pix` sheet and apply the [parent roster screen](../annual-photo-dyads/plan.md) to date, encounter, IDN and Males. Deduplicate by calendar date, encounter and catalogue ID. Retain singletons and keep each date together. Every year and encounter in scope was previously used. We read the parent aggregate of 685 eligible dyad links and error 0.097705 versus 0.068763 with historical excess. We have not opened workbook rows or computed the proposed disagreements or ranks.

Reconstruct the [#2427](https://github.com/DenisSergeevitch/whales2human/pull/2427) monthly reference and eligibility. For each dyad-year, HWI is twice its shared-roster count divided by its two total roster counts added together. The residual is HWI minus mean reference HWI. The reference preserves calendar-month roster sizes and per-ID attendance counts. Use the parent's sorted roster order, Curveball chains, 64-sweep burn-in, every fourth sweep, the first 128 reference draws per chain with seeds 660001 and 660002, exact margin check and mean chain gap limit 0.035. Require at least three rosters for each whale in each year and at least eight reference counts outside the mode in each of the two years. Apply the parent per-link minimum of ten dyads and eight distinct whales. Treat failed reference checks as inconclusive.

## Forecast at year-end

1. Take each index-year focal A and unordered pair of distinct candidates B and C with both A–B and A–C eligible for the link. The direct choice has the larger index-year residual.
2. Build a profile for each of A, B and C using only index-year rosters containing exactly one trio member. For each third-party ID the profile gives its number of shared selected rosters with that member. Require three such rosters and a nonzero profile for every trio member. The indirect choice has greater cosine similarity to A. The roster condition prevents direct pair sightings from contributing to the indirect profiles. Rebuild this comparison as a prespecified sensitivity removing every index date on which at least two trio members were photographed anywhere, retaining the same direct rule and link eligibility.
3. Freeze both choices using index-year observations. Abstain on a tie or agreement. Among disagreements, the winner has the higher next-year residual, with half credit to each on an exact outcome tie. Compare residuals as ratios of integer counts after multiplying by 256, and compare the nonnegative cosine similarities exactly by cross-multiplying their squared ratios. The target is conditional on the next year's attendance and roster sizes. These margins define support and the target reference, and provide neither method with candidate rank information.

## Score and stop

Average hits within focal–link, then focals equally within link, then links equally. Report raw wins, losses, ties, supports and exclusions by link, with exact cases and refusal reasons private. Require at least four links each with at least five focals among disagreements. Use all nonempty links in the weighted score. A direct score of at least 55% supports the directional expectation if the score stays above 50% on every deletion of a calendar year and of the dominant whale, and after excluding each unordered scored dyad in turn. Mirror the rule for an indirect win. Otherwise report an unresolved direction, and distinguish insufficient support from incompatible results.

Delete all links touching a removed year. Count the dominant whale by every scored case in which it is one of A/B/C, with ties broken by smallest catalogue ID. Delete every occurrence of a removed unordered dyad as A–B or A–C across all years and focal roles. Reweight remaining cases by the same rule. Report deletion ranges and raw case counts. These checks group repeated dyads and avoid treating linked years, cases or whales as independent evidence. Encounter logs can omit members and cannot distinguish relationship familiarity from kinship, habitat or field coverage. The disjoint-date sensitivity diagnoses dependence on same-date opportunity without creating fresh evaluation data.

The closest [#2427](https://github.com/DenisSergeevitch/whales2human/pull/2427) used the same months and compared direct history to margins alone. [T-2830](../../theories/current/neighbour-again.md) and [#3031](https://github.com/DenisSergeevitch/whales2human/pull/3031) used the same photographs and compared direct histories for cluster neighbours. This test contrasts a third-party profile with direct history for the same annual encounter-roster targets. [#2390](https://github.com/DenisSergeevitch/whales2human/pull/2390) audited date and encounter corroboration.

## Replay

```sh
python -I experiments/recheck-annual-third-party-rosters/score.py PHOTOS.xlsx
python -I experiments/recheck-annual-third-party-rosters/check.py PHOTOS.xlsx
```

Both will verify the digest before reading rows. The second implementation will rebuild rosters and pair counts via per-ID roster intersections, reproduce reference conditioning and independently compare the two nominations and outcomes. Keep raw values and case locators outside the repository.
