# Pre-Coda Planning Latency vs. Post-Coda Recovery Period Asymmetry

**Verdict:** `SYMMETRIC_OR_NULL` (exploratory reanalysis of familiar Dominica catalogues; no discovery-table row or progress bar changed)  
**Pre-registered plan:** [`experiments/pre-post-pause-asymmetry/plan.md`](../../experiments/pre-post-pause-asymmetry/plan.md) (frozen in commit `bfbe5d442`)  
**Full report & reproduction:** [`experiments/pre-post-pause-asymmetry/report.md`](../../experiments/pre-post-pause-asymmetry/report.md) · `python3 -I experiments/pre-post-pause-asymmetry/check.py`

## Question

Within contiguous within-whale sperm whale coda bouts (`0 < gap <= 10 s`), does the silent pause **before** a coda (`gap_pre`) scale more strongly with the upcoming coda's duration or click count (motor/cognitive planning latency), or does the silent pause **after** a coda (`gap_post`) scale more strongly with the preceding coda (post-utterance recovery/refractory period)?

## Key Findings

- **No pre/post pause asymmetry in `S19A` (`Focal == 1`, `n = 989` interior codas, `14` dates):** Within-`(Date, Tag)` demeaned `ln Duration` gave `r_pre = -0.3004` and `r_post = -0.2424`, yielding `Delta_asym = r_pre - r_post = -0.0581` (date-cluster bootstrap 95% CI `[-0.1673, +0.0197]`, two-sided within-date time-reversal permutation `p_rev = 0.1894`).
- **Autocorrelation-controlled partial correlations are also null:** With high lag-1 duration autocorrelation (`r = +0.9159`), controlling `r_pre` for `ln Duration_{i-1}` and `r_post` for `ln Duration_{i+1}` gave `r_pre_partial = -0.1503` vs. `r_post_partial = -0.0016`, `Delta_asym_partial = -0.1487` (95% CI `[-0.3787, +0.1842]`, `p_rev = 0.3893`). Equal-date paired asymmetry across `12` dates (`n >= 10`) was `-0.0207` (`7/12` positive) and per-whale asymmetry (`10` whales with `n >= 30`) split `5` positive / `5` negative.
- **Within-type guard (`S19A_WITHIN_TYPE`, `n = 961`):** Demeaning within `(Date, Tag, guy_coda_type)` eliminated both the negative pause-duration correlation and any asymmetry (`r_pre = -0.0024`, `r_post = -0.0224`, `Delta_asym = +0.0200`, 95% CI `[-0.0949, +0.0615]`, `p_rev = 0.6667`; partial `-0.0384`, `p_rev = 0.5172`). Thus the raw negative correlation in `S19A_PRIMARY` reflects between-coda-type bout composition rather than planning latency or refractory recovery.
- **Secondary `nClicks`, bout-cap, dedup, and `S01` overlap checks agree on null:** `nClicks` partial asymmetry `Delta_asym_clicks_partial = -0.1159` (`[-0.2564, +0.0455]`, `p_rev = 0.2474`); bout caps `5 s` (`p_rev = 0.2344`) and `20 s` (`p_rev = 0.2164`) and cross-tag dedup (`KEEP_ONE` `p_rev = 0.2224`, `DROP_BOTH` `p_rev = 0.2204`) remain null; `S01` (`sperm-whale-dialogues.csv`, `Whale == 1`, `n = 966`, demeaned by excerpt `REC`) also fails the threshold at `CAP = 10 s` (`Delta_asym = +0.1093`, 95% CI `[-0.0111, +0.2297]`, `p_rev = 0.1254`).
- **Structurally ineligible catalogues:** `S01/DominicaCodas.csv`, `S02`, `S03`, and `S782M` lack onset timestamps (`TsTo`) and cannot be tested.

## Next Step

Test whether pre/post pause asymmetry appears specifically at **coda-type transition boundaries** (when a whale switches coda type mid-bout) or in independent timestamped DTAG deployments from non-Dominica oceans where `Focal` attribution is verified against audio.
