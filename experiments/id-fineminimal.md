# Five changed clips suffice for one false offer and six for both

Starting from the original high/high alignment on the frozen [#2540](id-audioabsent.md) broad panel, **no assignment changing at most four clips can produce a fractional lag error**. Five changes admit an outsider offer of 5560 for February 3 query 216, labelled 5561. A sixth change admits a second offer of the same name for that query. The two errors share a query and reference 172.

| February 1 references | Minimum changed clips | Historical clips changed | Changed test reference | Original limit | New limit | Distance |
|---|---:|---|---|---:|---:|---:|
|172 and 185|5|22, 32, 33, 170|172|0.749596|0.831338|0.830275|
|172 and 196|6|22, 30, 32, 33, 170|172|0.729181|0.831338|0.830275|

Both slots originally abstain. The two minimal assignments leave query 216 unchanged. Their [specific center-set choices](id-fineminimal-witnesses.csv) reference one-based data rows of [the lag table](id-audioguardfineties-lags.csv). In each case the final allowed distance exceeds the actual distance by about 0.001064 samples. These small margins apply to the stored fractional estimates only.

A post-search [replay](id-fineminimal-replay.csv) applied each witness without modification across all 1,753 slots. Adding the clip 30 change to the five-change witness retained its error while also reaching the previously unresolved slot against 172 and 196. Since that slot requires six changes, six is also minimal for both errors together. All 15 candidate errors on 283 remain impossible. The other 1,736 slots were excluded by [the prior outer bounds](id-audioguardfinebound.md).

## Does one rule create the same error?

[Applying five consistent timing rules](id-finepolicy.md) gives 440 to 638 correct offers on 1,753 comparisons and no broad errors. These comparisons reuse 21 query clips on two dates. The unmixed subset has 13 hits and five to seven outsider errors in 34 comparisons.

[Changing one historical clip](id-finedeviation.md) suffices under two of the five rules. Under the smallest-scale, smallest-offset rule, changing clip 31 raises the acceptance limit from 0.827865 to 0.830691 samples. The distance stays at 0.830275. This switches the answer for query 216 from refusal to an incorrect name without changing the query or the two references.

## Proof and limitations

The [earlier witness](id-audioguardwitness.md) used ten changes and stopped at its first error. This [planned search](id-fineminimal-plan.md) visited 1,246 nodes across all 17 comparisons. Each historical clip has one choice wherever reused. Reference components are excluded from calibration and the query is later than every calibration day. This separation lets the search retain only the nearest incorrect winner at each exact evaluation cost. A smaller distance cannot make acceptance harder.

Each partial historical assignment bounds every triple by its largest remaining distance. Both medians preserve these upper bounds. A branch below the required distance cannot succeed. A branch already costing at least the incumbent cannot improve it. When only unchanged remaining clips fit a cheaper budget, checking that single completion suffices. Reverse-priority searches with budgets of four and five respectively failed to find a cheaper witness, visiting 54 and 85 nodes. The [search ledger](id-fineminimal-search.csv) records counts. Direct [daily medians](id-fineminimal-medians.csv) reproduce both witnesses.

This is an alignment sensitivity result on marked [S07](../SOURCES.md#s07-wham-clips) recordings with inherited [S01](../SOURCES.md#s01-dominica-dialogues) catalogue labels. It does not estimate the probability of joint changes or verify the emitter. The next useful check would independently resolve the timing choices for 172 and the shared historical clips.

## Independent enumeration

After the search, [a separate check](id_fineminimal_check.py) enumerated every combination of tied center sets for the two comparisons involving 216. It rebuilds daily medians from triples without using search bounds. Each comparison has 165,888 combinations of the relevant choices. For references 172 and 185, six combinations attain the minimum of five changed clips and 4,416 combinations yield an error in total. For 172 and 196, four attain the minimum of six and 1,152 yield an error. Repeated lag values can come from different center sets. These counts give no probability model for the choices.

## Replay

[Search code](id_fineminimal.py) checks hashes of the frozen tables. Use Python 3.11 with NumPy 2.4.6. From the repository root, save the [components](https://github.com/alitsvin/whales2human/blob/9b268fb332c15303455960873776184ffd7c496f/experiments/id-audioindependence-components.csv), [triples](https://github.com/alitsvin/whales2human/blob/30d757392f5c7cfdbdda9a11001efc344d3a5448/experiments/id-audiolink-triples.csv) and [screen](https://github.com/alitsvin/whales2human/blob/30d757392f5c7cfdbdda9a11001efc344d3a5448/experiments/id-audioscreen-clips.csv) under `../inputs/` with their original filenames. Credit to Sharma et al., Paradise et al. and the Dominica Sperm Whale Project for S01 and S07. @alitsvin with Codex.

```sh
python3 -IB experiments/id_fineminimal.py ../inputs
python3 -IB experiments/id_fineminimal_check.py ../inputs
```

[Five-way agreement](id-fineconsent.md) keeps three unmixed errors. They survive [all 6,912 joint assignments](id-fineadversary.md). Requiring [two disjoint reference pairs](id-finequorum.md) rejects those queries regardless of sound.

[Pulse profile agreement](id-finefusion.md) keeps all three persistent false offers and 11 of 13 correct ones. [Click spectrum agreement](id-finechannel.md) keeps two false offers and eight correct ones. The comparison uses six query clips on one date.
