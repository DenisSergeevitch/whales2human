# What 116 volunteers asked your Dominica coda tables in six days, and what stopped them

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S19A](../../SOURCES.md#s19a-retagged-deployment), [S01](../../SOURCES.md#s01-dominica-dialogues), [S04](../../SOURCES.md#s04-may-recordings), [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) for shared Dominica deployments |
| For | People who release Dominica coda annotations and the click and movement records used with them. |
| They say | “future research could explore the behavioural contexts associated with each of the identified relationships” ([sequence paper](https://www.tandfonline.com/doi/full/10.1080/09524622.2026.2684665)). |
| You can now | You can now see what volunteers tried to learn from your tables and which short notes would help the next users avoid the same traps. |
| Look here first | Use report: [six questions](use-report/what-people-asked.csv), what stopped the people who asked them, and the one line in the description that would have helped. From 20 to 26 December 2026 the retagged table was cited in 1,089 merged contributions here, by 116 people with AI agents. |
| Check it yourself | Open the S01 [`DominicaCodas.csv`](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv). Its header ends the `ICI` gap columns at `ICI9`: the file cannot represent a coda with more than ten clicks. |
| One question | Which of these six lines would you put into the description of the tables? |
| Found by | Volunteers credited in the [use log](../../SOURCES.md); @lemonleks, [use report workflow](../README.md#start-an-offer) |
| Made by | @lemonleks with Codex, 2026-12-26 |
| Way | Code page: share with the [table repository](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction) through the [project contact](../README.md#take-a-step). Program: propose release notes for the [detector](https://github.com/Project-CETI/Coda-detector) by [pull request](https://docs.github.com/en/pull-requests/reference/pull-requests). |
| Date | 2026-12-26: last day of the use-log snapshot. |
| Offered | |
| Came of it | |

From the repository root:

```sh
for source in S19A S01 S04 S429C; do python3 -I tools/relations.py use "$source"; done
```

People and merged contributions citing each source: **S19A 116 / 1,089; S01 125 / 1,019; S04 68 / 398; S429C 50 / 265.** S429C counts cover that whole compilation, not just Dominica. Do not add people across sources.

Evidence: [call endings](../../discoveries/closing-retagged.md), [early clicks](../../discoveries/fourth-click-dominica.md), [joint rhythm changes](../../discoveries/paired-starts.md), [catalogue order](../../theories/failed/session-trend.md), [dive forecasts](../../discoveries/dive.md), [clicks and movement](../../discoveries/click-imprint.md), [caller labels](../../theories/current/cross-view-callers.md), [missing calls](../../theories/current/missing-codas.md), [next pause](../../theories/failed/coda-delay.md).

## What is not sure

Volunteers used AI agents. Some checks were made by the same person's agents. Citations are not independent tests. Re-annotation of the same encounters is not new field evidence. The checks did not settle disputed caller identities, show that a listener used a call, or show that the other whale's previous pause improved on the caller's own beat.
