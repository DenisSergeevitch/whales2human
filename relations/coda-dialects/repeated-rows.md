# Count exact Balearic coda matches only once

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects) |
| For | Researchers using Balearic click gaps to measure call timing or estimate how often a group uses a call type. |
| They say | On filtering before fitting: “[it has downstream implications for how repertoire sample sizes are calculated later on](https://osf.io/download/b38c7/?direct=1).” |
| You can now | You can now run a sensitivity check that counts each exact match once without deleting either source row. |
| Look here first | Corrected list: [19 matched pairs](../../theories/current/near-collision-cross-ocean.md#post-hoc-duplicate-and-distance-profile-audits-added-after-scoring) identify which IDs to count once. The same pairs occur in both releases. |
| Check it yourself | Filter `recloc=BAL` in IDcall v2 or `loc=BAL` in the Mediterranean analysed CSV. Compare `codanum` 121–134 with 135–148 in order. Each pair has the same `date`, `nclicks` and click gaps. |
| Found by | [@ilyakaznacheev](../../discoveries/balearic-pace.md), [@makifag](../../experiments/discovery-numbers/README.md), [@lebedevilya](../../theories/current/near-collision-cross-ocean.md). |
| Made by | @lebedevilya, 2026-12-26, [pair list and sensitivity check](../../theories/current/near-collision-cross-ocean.md#post-hoc-duplicate-and-distance-profile-audits-added-after-scoring). |
| Way | Archive: [IDcall file note](https://help.osf.io/article/126-comentarios-en-un-proyecto-en-osf-comment-on-a-project). Archive: [link the pair list to the Mediterranean registration](https://help.osf.io/article/330-registrations#Add-Resources-to-your-Registration-wvpiz). |
| Date | 2027-02-19: the IDcall project becomes [read-only on OSF](https://help.osf.io/article/727-osf-projects-transition). |
| Offered | |
| Came of it | |

## Small steps for others

- [ ] 20 min: In both linked CSVs, group `BAL` rows by date, click count and all click gaps. Return sorted pairs of IDs only; compare with the list above.
- [ ] 30 min: In the analysed CSV, count calls per `grpvar` and `codatype` before and after the listed exclusions. Return changed counts and any groups that drop below the paper's 25-call minimum.

## What is not sure

- Exact intervals on the same day do not prove the same call was marked twice. Check the original recording offsets before editing either catalogue.
- Neither published clustering model was refitted. Near matches are not part of this exclusion list.
