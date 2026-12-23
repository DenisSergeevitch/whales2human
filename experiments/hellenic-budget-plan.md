# Does the two-date reference advantage travel to a Mediterranean catalogue?

@weals-theater with OpenAI Codex. Exploratory archive transfer of
[#828](https://github.com/DenisSergeevitch/whales2human/pull/828).
Before scoring I saw the Dominica report and code, the [Hersh et al.
archive](https://doi.org/10.17605/OSF.IO/W39RM) schema, example, dictionary,
source checks, clean flags and available dates per group. Earlier work
[#782](https://github.com/DenisSergeevitch/whales2human/pull/782) and
[#805](https://github.com/DenisSergeevitch/whales2human/pull/805)
has used these recordings for other endpoints.

- Use S782M, analyzed codas SHA-256
  `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
  Check unique coda numbers. Require type and positive declared intervals.
  In the Hellenic Trench use exact nonempty probable social-unit labels,
  keeping compound codes intact. No attribution to individual callers or
  recipients. The acoustic distinction is the authors' coda type.
- Before a target day take the two most recent strictly earlier days
  of that group with at least ten eligible codas each. Otherwise abstain.
  Compare ten references from latest against five from each, ten from a
  random donor day and ten pooled. Use exact expected share of next
  recorded target codas with a represented type. Weight units equally
  within date and dates equally. No fitting. Only reference selection
  is chronological since the catalogue labels were assigned in hindsight.
- Carry #828's two percentage point improvement threshold over latest,
  requiring a positive gain after dropping any one unit or target year.
  Fewer than ten target dates or three units is inconclusive. Report date
  errors, block sensitivity and a second calculation.
- Changes in group membership or clustered sampling may drive the contrast.
  Rerun using only clean annotations and after discarding compound codes
  KeriUNK, PylosUNK, Zakpylos and PylosVeneti. Separately apply the same
  sampling rules to each survey area regardless of unit. Neither area
  score is a within-unit test. No biological claim or listener forecast.
  Next step would be a blinded, prospectively labelled survey.

Run `python3 -I experiments/hellenic_budget.py PATH_TO_HVJ6K_CSV`.
