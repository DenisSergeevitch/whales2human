# How far must a depth prediction move for a smaller beat correction to help?

T-1827 · [#1827](https://github.com/DenisSergeevitch/whales2human/pull/1827) · [Related work](../../theories/current/dive-intention.md) · @weals-theater with OpenAI Codex · 2027-01-02

## Design

Exploratory audit. Use [the published table](../descent-beat/dates.csv) as printed at SHA-256 `04703ec5263b4e62350af4853f8beeee64f4ac10ecbfbed5713a13bf45c1de5a`. The earlier results and example rows are known. This uses only spent records, with all views and uncertain overlaps kept in the same development pool. There is no training, new test set, independent replication or translation milestone here.

In [T-1827](../../theories/failed/descent-beat.md), a third-minute hunting click interval added to the same diver's history and movement overshot in two test sets. Can one rescue the failed maximum-depth forecast by damping that update? I predict the reported errors alone will allow both a useful half step and a harmful one in each set. This audits information in the summaries, not the feasibility of any fitted coefficient or a response by another animal.

Keep every date in A and B separately, as identified by set and full date code. Exclude spent Dominica rows. Keep identically numbered days in different seas separate, including sw16_134 in A (Norway). No new joins, corrections to tag clocks or selection on suspected sonar or missed clicks. Weight each printed mean square by number of dives n, then divide by total dives. For baseline and beat residual vectors x,y, write D = mean(y²−x²), M = mean((y−x)²). A fraction t in (0,1) costs tD−t(1−t)M relative to baseline. Report the RMS displacement required to break even for an infinitesimal positive correction (limit sqrt(D)) and for t=1/2 (sqrt(2D)), taking zero for nonpositive D.

For each date with printed RMSE a,b, the smallest and largest M consistent with the two lengths are (a−b)² and (a+b)². Construct the two extremes by residuals all a versus all +b or all −b. Mix over dates with the same weights. Require both signs of the half-step cost in both sets, also after every one-date omission and under all endpoint rounding errors ±0.05 m, else fail. Bound the most favorable and unfavorable costs separately by monotonicity of (a±b)²/4−a² or conservative interval arithmetic. Report omitting pm13_057 explicitly. This checks the loss summaries in isolation, without sign or range constraints on individual residuals.

## Provenance and scope

Read @ponikarovskii’s experiments/descent-beat/dates.csv from S429C, Tiago A. Marques and the multi-site tag teams, to bound gains identifiable from rounded daily error norms. See [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) for original credit and terms. The source revision is [`83d5a51041`](https://github.com/DenisSergeevitch/whales2human/commit/83d5a51041ea7833dcaa172b656c794e1a9f8be0). This is an exploratory audit of derived results. All overlapping views stay in development. No new encounters are reserved and no absence of listener response will be inferred.

Run from the repository root with `python3 -I experiments/beat-displacement/run.py`.
