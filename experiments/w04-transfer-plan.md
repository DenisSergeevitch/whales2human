# Plan · Does a launch timing rule transfer unchanged to recordings it never saw?

Track [T-28](https://github.com/DenisSergeevitch/whales2human/pull/28) · owner @vsem-azamat · frozen 2026-12-20 before any outcome of the scored test was computed.

> **Note added in review (not part of the frozen text).** The frozen revision is [`9ee46d8`](https://github.com/vsem-azamat/whales2human/blob/9ee46d8344f9f2ec53039cdd206d2554209dd37b/experiments/w04-transfer-plan.md). Source IDs were relabelled only: S28M was S13 and S28V was S14, because other PRs use S13 and S14 for different sources. The maintainer also narrowed the scope wording: phrases such as "it never saw", "unseen", "untouched", "new encounters" and "never used by any launch result" in this plan mean recordings outside the published W04 launch comparison. Some of these recordings had been examined earlier within the project. Nothing else in this plan changed.

Agent: Claude (Opus 5.5) in Claude Code, run as a multi-agent workflow: a planning agent, an analysis agent, an independent checking agent that reimplements the count, and a finalizing agent; a shared local board passed data facts between three tracks.

## Why the question changed from "the Mediterranean" to "unseen Caribbean encounters"

The track was opened to transfer [W01](../discoveries/closing.md) or [W04](../discoveries/fourth-click.md) to the Mediterranean coda collection of Hersh et al. 2026 (planned source S28M, below). Scouting the **structure** of that collection (no outcome computed) shows that neither rule can be tested there.

| Mediterranean structure (S28M `data_MedSpermWhales_RawCodas.csv`) | Count |
| --- | ---: |
| Codas · Balearic Islands / Hellenic Trench | 5,291 · 2,752 / 2,539 |
| Recording dates · Balearic / Hellenic | 112 · 73 / 41 (2003–2021) |
| Repertoire groups (`grpvar`) · files | 116 · 357 |
| Click range kept by the authors (README) | 3–10 clicks only |
| Codas with ≥ 9 clicks (W01 needs click nine) | 113 |
| … of which pass the W01 opening (pace 30–60 ms) | 9 (5 Hellenic, 4 Balearic) |
| Codas with the W04 opening (gaps 1–2 ≥ 220 ms, gap 3 in [15, 160) ms) | 1 (Balearic, mild), 0 sharp |

* **W01 is untestable by construction.** The authors kept only 3–10-click codas. A W01 forecast is issued at click nine or ten, so at most one click can follow, and every forecast "succeeds" whatever the whales did. The matched peers are capped the same way. A score would measure the archive's click cap, not the whales.
* **W04's precondition is essentially absent.** The Mediterranean dialects are Slow 3+1 and Fast 3++1 (Hersh et al. 2026): regular clicks followed by a long final gap. The W04 opening, two long gaps followed by a short one, occurs once in 5,291 codas and never in its sharp form.

This is itself a transfer result about scope: in this independent population the launch timing rules have no eligible opportunities, so they neither transfer nor fail. We report it as an abstention with the counts above, not as evidence for or against either finding.

The same S28M deposit merges the Mediterranean codas with the Eastern Caribbean codas of Vachon et al. 2022 (planned source S28V). The fuller original S28V table has dates, locations, units and codas up to 12 clicks. Much of it overlaps the Dominica data behind W04, but some of it does not: Dominica in 1984–1995 and 2018–2020, and other islands. Those encounters were never used by any launch result. **The scored question is therefore: does the W04 fourth-click forecast, frozen exactly as published, hold on Caribbean encounters it never saw, recorded and annotated by other teams?** This is the most informative transfer the downloaded data permit with a pre-existing rule. It is a new-encounter test within the same Caribbean population, not a transfer to a new population, and we will say so.

## The prediction

| Item | Frozen choice |
| --- | --- |
| Acoustic distinction | W04: after two long gaps (each ≥ 220 ms), gap three is in [15, 160) ms. Ratio = gap 3 / mean(gap 1, gap 2). **Sharp** if ratio < 1/3, else **mild**. |
| Prediction time | At click four, once gap three is known. Nothing later in the coda is used to classify. |
| Caller | The whale producing the coda; the source gives no individual caller. Unit labels (`SGUnit`) are used only descriptively. |
| Recipient | None. This is a timing finding about the caller's own sequence ([AGENTS.md](../AGENTS.md): reliable timing discoveries belong here). No claim about a listener. |
| Behaviour and horizon | Whether the annotated coda reaches **seven clicks** (`NumClicks ≥ 7`). |
| Unit of comparison | One coda; uncertainty and decisions are grouped by **date key** (year-month-day plus location label; a blank location is its own label). |
| Expected direction (W04) | Matched sharp openings reach seven more often than mild peers with similar first two gaps. |
| Strongest competing explanation | **Annotation conventions.** Where a team closes a coda (and which lengths it keeps) could create or erase the effect ([T03](../theories/current/endings.md), PR #7). S28V combines 1981–1995 Whitehead-lab annotation and 2018–2020 annotation by different people and equipment, and keeps at most 12 clicks. A second rival is repertoire: sharp openings may belong to a few units' coda types. Same-date matching controls this only partly. |

## Data, eligibility and abstention

* **Input.** S28V `rsos211737_si_002.xlsx`, sheet `FULL`, SHA-256 `0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8` (figshare MD5 `021e1d78299cabe3ada23a2b3ead991d`). Read as zipped XML with the standard library only. No macros, code or notebooks from the source are run.
* **Untouched encounters only.** Drop every row from 2005–2016, the years of the DSWP collection behind S01 (`DominicaCodas.csv`, dialogue dates and the spent F04 dates). Drop 2018-05-20, 2018-05-23 (S04) and 2023 (S05) if present. What remains is 1981–1995 and 2018–2020, every location.
* **Row checks.** Exclude rows whose number of nonzero intervals is not `NumClicks − 1`, or with a nonpositive interval inside the coda, and report the count.
* **Duplicate views.** The [W01 rule](README.md#which-recordings-count): on the same date key, drop a coda if an already kept coda with the same click count on a *different* `REC` has every gap within 2 ms.
* **Eligibility.** `NumClicks ≥ 4` and the W04 opening above. Every other coda abstains.
* **Matched comparison (W04 text, implemented from [the finding](../discoveries/fourth-click.md)).** For each sharp case, candidate peers are mild codas on the same date key whose first and second gaps each lie within a factor of 1.15 (larger / smaller ≤ 1.15). Rank by (ln g1 − ln h1)² + (ln g2 − ln h2)²; ties keep file order. Take up to three. The case's expectation is the peers' fraction reaching seven; sum across cases and round only at the end. A sharp case with no peer abstains from the matched score and is listed.

## Score, uncertainty and decision

Primary score: matched sharp codas reaching seven, **O**, against the summed peer expectation, **E**.

* Uncertainty: per-date table of O and E; 95% interval for O − E from 10,000 bootstrap resamples of date keys (seed 20261220); leave-one-date-out O − E; the same split by era (1981–1995, 2018–2020) and by island. A Poisson-binomial tail probability using the peer fractions is reported as descriptive only, since codas on one date are not independent.
* **Underpowered → inconclusive:** fewer than 10 matched sharp cases or fewer than 4 date keys with a matched case.
* **Transfer holds:** O ≥ 2E **and** O − E ≥ 3 **and** O > E after dropping the date key with the largest O − E **and** more date keys with O > E than with O < E.
* **Transfer fails:** O − E ≤ 1 or O ≤ 1.25E (no better than the weak Pacific comparison, 5/19 vs 4).
* Anything else is inconclusive. Thresholds will not be changed after scoring; any extra analysis is labelled exploratory.

Secondary, descriptive: raw sharp and mild fractions reaching seven, per era and island, beside the [W04 table](../discoveries/fourth-click.md#the-prediction).

**Implementation check.** Because W04's pairing code is not published, the same code will first be run on the W04 "Older Dominica 2005–2012" subset of S01 `DominicaCodas.csv` (published 4/11 sharp, 4/7 vs 1 matched). Agreement or a discrepancy is reported; it does not gate the primary score. An independent agent then recounts O, E and the eligibility table with a second implementation.

## What this cannot show

The test cannot separate a whale's plan from an annotator's boundary unless the effect differs between annotating eras. Codas longer than 12 clicks are absent from S28V; their exclusion removes would-be "reached seven" cases from whichever group produces them. If sharp openings lead to longer codas, the cap works against W04. No individual, listener or meaning is inferred.

## Data already examined (honest record)

* Mediterranean S28M: column structure, the counts in the table above, the overall count of codas with ≥ 9 and = 10 clicks. No W01 or W04 outcome.
* S28V sheet `FULL`: column names, row counts by location and year, the overall click-count histogram of all 18,063 codas (not split by opening), and the numbers of sharp and mild W04 openings by location, year and day. No outcome was computed for any sharp or mild case.
* S28V-derived file in S28M (`MedCarib`): counts of W04 openings by location.
* Published W04 and W01 results, and the summary of upstream PR #25 (continuous W04 ranking on S01, S02, S05), which uses no S28M or S28V data.
* Earlier session scouting of S01 `DominicaCodas.csv` (IDN counts, unit membership) and literature; no outcome of this test.

The W04 rule was chosen by the launch team after inspecting Caribbean collections. The encounters selected here were not part of that inspection, so this is a confirmatory test of a frozen rule on new encounters, not exploratory, for the S28V subset. The Mediterranean abstention is a structural count.

## Planned sources

* **S28M** Taylor A. Hersh, Paraskevi Alexiadou, José María Brotons, Margalida Cerdà, Enrico Pirotta, Alexandros Frantzis and Luke Rendell, *Dialect variation in Mediterranean sperm whales shows evidence of cultural evolution in an isolated population*, Proc R Soc B (2026), doi:10.1098/rspb.2026.0165. Data and code: OSF registration https://osf.io/w39rm/, CC BY-SA 4.0. `data_MedSpermWhales_RawCodas.csv` SHA-256 `6e8ddf2e64ec3082e7075de11d49690a6c6d62af62cdb3d1e6dac6ecd94437b7`; `data_MedSpermWhales_MedCarib_AnalysedCodas.csv` SHA-256 `a8298ae9d3523b4f6e05d7b24298bcab36c615313597df7941d046e7c7fe2ebd`. Any derived summary committed here carries CC BY-SA 4.0.
* **S28V** Felicia Vachon, Taylor A. Hersh, Luke Rendell, Shane Gero and Hal Whitehead, *Ocean nomads or island specialists? Culturally driven habitat partitioning contrasts in scale between geographically isolated sperm whale populations*, R Soc Open Sci 9:211737 (2022), doi:10.1098/rsos.211737. Supplement on figshare, doi:10.6084/m9.figshare.19732274, CC BY 4.0. Field collection by the Whitehead lab, the Dominica Sperm Whale Project and the survey teams credited in the paper.

No source data will be committed. Inputs stay under `$D`. The scoring script and a per-date summary go in `experiments/`.

## Related work

[W04](../discoveries/fourth-click.md) · [W01](../discoveries/closing.md) · [T03](../theories/current/endings.md) · upstream PR #25 (W04 continuous ranking, different data) · PR #7 (T03 May boundaries).
