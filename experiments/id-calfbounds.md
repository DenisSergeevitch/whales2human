# The missing names can reverse the hit advantage unless unit limits apply

[Plan 4716578b1](id-calfbounds-plan.md) · [Joint feasible set](id-calfbounds-joint.csv) · [Bounds and omissions](id-calfbounds-summary.csv) · [Overlap](id-calfbounds-overlap.csv) · [Code](id_calfbounds.py)

Peer type uses other calls on the day to predict unit. Own type
uses only the query for unit. Global searches without a unit filter.
All three use the same predicted type and chronological name templates.
On 4,116 S24G calls they issue 315, 483 and 403 names respectively.
Among scored calls they recover 125, 101 and 65 catalogue names.
But 107, 252 and 219 offers respectively lack individually scored
truth. These are exact bounds for the stated assignments, with
no extrapolation from labelled cases.

| Truth allowed on 2,419 unscored calls | Peer minus | Correct difference | Wrong difference |
|---|---|---:|---:|
| Unrestricted | Own |−138 to +41|−209 to −30|
| Unrestricted | Global |−135 to +143|−231 to +47|
| Same recorded unit | Own |+22 to +25|−193 to −190|
| Same recorded unit | Global |+54 to +66|−154 to −142|

**Without unit assumptions, fewer errors than own type is the only
guaranteed full-panel advantage.** Even that bound can reverse after
excluding unit J. With the unit restriction both advantages survive
every day or unit omission. The smallest remaining hit gains are
three versus own and 15 versus global. The unit restriction is an
evaluation assumption. A catalogue social group need not identify
the source of every recorded sound.

## Reversal thresholds

On rows with unknown truth, count correct rival-only suggestions
minus correct peer-only suggestions, including cases where both
give different names. Equal offers cancel. To erase the hit advantage
this net count must reach 24 versus own or 60 versus global.

* Strict reversal requires a net 25 or 61. At most two own-only
  and six global-only hits can match the recorded unit. At least
  **23 or 55** cross-unit correct rival suggestions respectively
  would therefore be required. These minima are attainable
  separately if no offsetting peer-only answer is correct.
* Wrong difference equals issued difference minus correct difference.
  For peer to make more mistakes than global, the rival needs a net
  149 extra correct unscored offers, at least 143 across units.
  Against own this would need 193, exceeding the 162 possible.
* Treating all four 59871 rows as definitely outside the gallery
  changes nothing. All methods withhold there. Neither ID in the
  160 paired 6070/6068 cases was enrolled. All offers to that pair
  remain errors under either allocation.

Among 2,415 zero-ID calls, peer and own give the same name 90 times
and different names six times. Peer alone answers 11 and own alone
156. Against global these counts are 24, one, 82 and 194. The
calculation allows a common truth per row: any distinct proposed name
or a different, potentially unseen name. It sums feasible pairs of
hit differences across rows. The unrestricted joint set contains
49,325 integer pairs, including assignments where peer loses to both.
The lower bounds cannot be attained together. At −138 against own,
the lowest attainable global contrast is −130. The unit-constrained
set has 46 pairs. No individual identity is imputed.

## Replay and limits

Use the Gero, Whitehead & Rendell [S24G workbook](../SOURCES.md#s24g-identity-cues).
These are reused, unordered daily batches. The earlier local comparison
(e2a7e1447) fixes all three prediction rules. The script rechecks
marginals by counting discordant feasible names directly. An initial
omission table used a stale date variable. The corrected replay checks
all 78 dates and 528 unique rows with filled bounds. Aggregate
differences were unchanged. A useful next test needs independent
validation of whether the supplied unit constrains true sources on
otherwise unnamed calls.

```sh
python3 -IB experiments/id_calfbounds.py ../inputs
git diff --exit-code -- 'experiments/id-calfbounds-*.csv'
```
