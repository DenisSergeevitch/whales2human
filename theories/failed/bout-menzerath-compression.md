# Bout-level Menzerath-Altmann compression across multi-ocean coda catalogues

**Verdict:** `HETEROGENEOUS_OR_NULL` (exploratory reanalysis of familiar public catalogues; no discovery-table or progress-bar changes)  
**Pre-registered plan:** [plan.md](../../experiments/bout-menzerath-compression/plan.md) (frozen at `c25ccc132`) · **Full report:** [report.md](../../experiments/bout-menzerath-compression/report.md) · **Independent verifier:** [check.py](../../experiments/bout-menzerath-compression/check.py)

## Question

Controlling for coda type (or click count when coda type is absent) and canonical recording date, does individual coda duration (`ln Duration`, secondary `ln mean_ICI`) compress as the containing contiguous bout length (`ln L_bout`, inter-coda gap `<= 10 s`, sensitivities `5 s` and `20 s`, `L >= 2`) increases?

## Why the pre-registered cross-ocean hypothesis failed

1. **Timestamp availability limits cross-ocean testing:** Of the four audited public catalogues, only Dominica (`S19A`, 14 canonical ISO dates after Hebrew-month normalization; and overlapping `S01`, 13 dates, ~96% shared codas) contains within-recording timestamps (`TsTo`). Mediterranean `S782M` has no timestamps (allowing only a coarse recording-file coda-count proxy `L_file`), and Galápagos `S03` (`687` raw / `676` valid rows across `23` dates) has neither timestamps nor recording/file/bout IDs and is structurally ineligible.
2. **Mediterranean coarse file-count proxy (`S782M`) is null:** After dropping `412` contaminated rows and removing the known exact-duplicate Balearic rows (`19` in raw, `17` inside clean), within-`(Date, codatype)` OLS on `ln(L_file)` (`3,346` codas, `268` files, `64` dates) gives `beta_pooled = -0.004919` (date-cluster bootstrap 95% CI `[-0.020848, +0.006580]`, permutation `p = 0.5601`, `beta_eq_date = +0.005742`, `32/64` dates negative). Both `BAL` (`-0.000463`, `p = 0.9673`) and `HEL` (`-0.014342`, `p = 0.2067`) span zero.
3. **Dominica `S19A` shows a short-threshold, type-concentrated within-whale signal that fades at longer bout definitions:** In `S19A` (`Focal == 1`, `T_bout = 10 s`, `L >= 2`, `1,290` codas, `201` bouts, `14` dates), within-`(Date, guy_coda_type)` `beta_pooled = -0.046220` (95% CI `[-0.056218, -0.037147]`, bout-label permutation `p = 0.0262`, `13/14` dates negative, LODO `[-0.048235, -0.043953]`), replicated by `ln mean_ICI` (`-0.045450`), `T_bout = 5 s` (`-0.063365`, `p = 0.0055`), cross-tag dedup (`-0.044973`, `p = 0.0417`), and within-bout position control (`-0.046304`). However, the effect becomes null under `T_bout = 20 s` (`-0.021378`, `p = 0.3017`), the native `Bout` column (`-0.006980`, `p = 0.7588`), equal-date weighting (`-0.028826`, 95% CI `[-0.065683, +0.028197]`, `p = 0.3569`), and `nClicks`-only stratification (`S19A` `+0.026582`, overlapping `S01` `+0.027947`), and is concentrated largely in `1+1+3` (`-0.072343`, `809` codas) while `5R1` is flat (`-0.001270`, `208` codas).

## Next

Test whether the Dominica `T_bout <= 10 s` `1+1+3` compression slope replicates on timestamped, caller-resolved non-Dominica recordings (e.g., Pacific or Mediterranean continuous audio with coda onset timestamps and coda-type labels).
