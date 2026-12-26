# How much does click number add to a wait?

[T-3475](../../theories/failed/when-done.md) · [Plan](plan.md) · [Later filter checks](overlap-plan.md) · [Estimates](expected.json) · [Matched rows](filters.json)

## An age-only lower bound

At a given age $d$ since the latest click, count the $L$ final clicks and the $C$ nonfinal clicks whose **next** gap exceeds $d$. We use the next gap only to learn the rule on older rows or to evaluate a prediction. At issue time we see just the prefix. The training estimate at rank $k$ is $(L_k+q)/(L_k+C_k+1)$, with ranks pooled from nine, where $q$ is the training fraction $L/(L+C)$ pooled over all ranks. The pooled term contributes one pseudo-observation.

From the third click onward, integrate the squared error in final status up to one second after each click, stopping earlier at the next click. Sum and divide by the number of codas with at least three clicks. The integrated error is expressed in **milliseconds of squared loss per row**, not milliseconds of timing error. Long codas contribute more prefixes. Changing the inclusion of one endpoint in a continuous integral does not affect its value.

Give the rival the answers in the **evaluation** table. For a fixed age and any probability $z$, if $L+C>0$,

$$
L(1-z)^2+Cz^2=\frac{LC}{L+C}+(L+C)\left(z-\frac{L}{L+C}\right)^2 .
$$

The first term is the lowest possible loss using only $d$. Empty cells cost zero. Integrate this minimum over the same prefixes. This rival can change with every waiting time, even at ages seen only in the test table. It is stronger than an honest fitted age-only rule.

Divide again by rank. Let $u$ be the best empirical age-only probability, $v$ the best empirical probability for each rank and age, and $p$ the prediction learned in Dominica. Let $w$ be the number of prefixes still waiting in each rank and age cell times its width, divided by eligible rows. Then

$$
\mathrm{loss}(u)-\mathrm{loss}(p)
= \sum w(v-u)^2-\sum w(v-p)^2 .
$$

The first term measures how much a perfect fit to these ranks can add to age alone. The second measures mismatch of the earlier rule to this particular table, including sampling noise. To see why transfer can fail, compare the Caribbean catalogue ($78.01-21.01=57.00$ ms saved) and the Pacific ($14.76-56.53=-41.77$ ms). In the Mediterranean, $74.81-78.38=-3.57$ ms. These are arithmetic decompositions of the scores. They cannot identify a cause for a repertoire difference.

[Endpoint.lean](Endpoint.lean) proves the loss identity, nonnegative excess, the lower bound and the difference of excesses for finite lists of nonnegative rational weights. Use one cell per age for the lower bound, then age by rank for the difference. [CheckEndpoint.lean](CheckEndpoint.lean) checks the signatures. The input counts, mapping into cells, numerical integrals and logistic models are outside Lean. [Python](endpoint.py) uses antiderivatives of step functions and [R](verify_endpoint.R) counts surviving prefixes on the union of breakpoints. They share the prepared input.

## Transfer from 2,341 complete A rows

All estimates use [S19A](../../SOURCES.md#s19a-retagged-deployment). The two May panels include other-labelled rows only. The other catalogues assess row endings without a recipient label. Collections are reused, the early Pacific observations predate the fit data, and dates may share groups. No result here tests a listener.

| Evaluation | Rows | Dates | 250 ms | Fitted age only | Age-only minimum | Rank and age | Reduction vs minimum |
|---|---:|---:|---:|---:|---:|---:|---:|
| [S04](../../SOURCES.md#s04-may-recordings) 20 May | 186 | 1 | 253.02 | 197.10 | 124.00 | 63.38 | +48.9% |
| S04 23 May | 55 | 1 | 353.35 | 226.67 | 193.80 | 134.62 | +30.5% |
| [S05](../../SOURCES.md#s05-birth-encounter) 8 July 2023 | 5,723 | 1 | 254.41 | 196.50 | 117.63 | 38.07 | +67.6% |
| [S02](../../SOURCES.md#s02-pacific-codas) Pacific | 24,064 | 255 | 318.79 | 235.35 | 210.73 | 252.51 | −19.8% |
| [S03](../../SOURCES.md#s03-galapagos-codas) Galápagos | 684 | 23 | 351.38 | 237.63 | 215.51 | 252.34 | −17.1% |
| [S28V](../../SOURCES.md#s28v-caribbean-repertoires) 2019–20 | 6,178 | 57 | 272.60 | 213.15 | 172.62 | 115.62 | +33.0% |
| [S782M](../../SOURCES.md#s782m-mediterranean-dialects) Mediterranean | 4,848 | 110 | 301.37 | 212.98 | 168.20 | 171.77 | −2.1% |

The first five panels failed the all-panels criterion. The last two were added later, with this estimator unchanged. Allowing the rival a *different* best fit every day, the rank estimate won on 45/57 Caribbean dates, 24/255 Pacific dates, 5/23 Galápagos dates and 57/110 Mediterranean dates. Omitting any one Caribbean date leaves 53.02 to 63.66 ms saved against the pooled minimum recomputed on the remaining rows. Removing all five-click calls in that table leaves 2,236 rows where rank loses 53.7%. This selection uses future length and is only a composition check.

**Earlier local observations.** In each Pacific archive separately, restrict local calibration to dates at least four days before each test date. Earlier rows supply their final and continuing counts by rank. For the lengths-only transfer, use the original survival fraction of next gaps at each rank. With full local fitting replace that fraction too. The same days enter all columns. No earlier day was available for the first S02 date and the first three S03 dates. This was a diagnostic after the failures.

| Archive | Rows / days | Unchanged | Local lengths | Local lengths and gaps | Age-only minimum |
|---|---:|---:|---:|---:|---:|
| S02 | 24,010 / 254 | 252.32 | 221.08 | 203.50 | 210.59 |
| S03 | 570 / 20 | 241.16 | 221.84 | 214.22 | 204.61 |

The local fit beat the pooled Pacific bound by 3.37% but beat the individual-day bounds on only 77/254 dates. It lost 4.69% to the pooled Galápagos bound. These are sequential scores, without independent animals or simultaneous controls. [Method](local_lengths.py) and [R check](verify_lengths.R).

## Why our rows and questions differ from #3261 and #3284

The [additional plan](overlap-plan.md) was committed after reading the other studies. [Filter check](filter_check.py) and [independent integration](verify_filters.R) keep our training and loss fixed. The following numbers are for our end estimates.

**[#3261](../../theories/failed/w01-birth-rival.md), @aklto.** Their test asked if a 100 ms slowdown adds to a stopping model already given the number of clicks, pace and elapsed time. It found no detectable improvement on one birth encounter. Removing the six [shared-click rows](../../theories/failed/overlap-audit.md#where-the-same-ending-counted-twice) in our broad S05 panel changes the reduction from 67.64% to 67.75% (5,717 rows). The 17 files still give one encounter.

We also matched their 90 eligible rapid codas after those exclusions. They scored 715 opportunities up to the first trigger, predicting at most two further clicks. We have 814 prefixes from nine onward because we keep listening through the last click. **At this entry time our count cannot help against the empirical minimum.** Every rank is now coded as nine. The learned probability is a function of age alone, so the lower bound already applies to it. The observed loss is 134.63 versus 129.64 ms (+3.85% error). This is a limit of our encoding and a useful negative control. It says nothing about the value of hearing a slowdown.

**[#3284](https://github.com/aklto/whales2human/blob/c3a6bf118f7a45fcc8dca62b21cf34435e85afc3/theories/failed/slowdown-heldout.md), @aklto.** They trained on S02 and tested a doubling of gap length at clicks 3–9 on 3–10 click codas, in bits per coda with groups weighted equally. Their improvement in the Caribbean and loss in the Mediterranean do not validate or refute our method. Our loss also charges time after click ten and weights rows equally.

| Matched catalogue | Codas | Clicks 3–9 in #3284 | Our prefixes including click ten | Our reduction |
|---|---:|---:|---:|---:|
| S28V, 3–10 clicks | 6,086 | 21,347 | 21,502 | +34.95% |
| S782M, clean before removing repeats | 4,878 | 11,713 | 11,734 | −2.05% |

Their review identified three S28V rows with sub-3-microsecond gaps. Dropping the three rows below 10 microseconds yields +34.96% on 6,083 capped rows and +33.03% on 6,175 uncapped rows. We did not repair their times. Our primary Mediterranean panel excludes all second copies listed in [#3340](https://github.com/sergey-nechaev/whales2human/blob/3dc8741d1156e2afa3e551c01db761d65c5b0955/experiments/mediterranean-repeats/README.md), reducing the clean list by 30. Removing the ten-click ceiling cases too leaves −1.97%. The signs survive these filters. No claim about the [W01 discovery](../../discoveries/closing.md) changes.
