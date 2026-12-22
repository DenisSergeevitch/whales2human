# T-1264 follow-up · Would this comparison notice a partner effect?

@Volodymyr4K, with Claude Code · Added after the [matched-loss result](../theories/failed/partner-loss-audit.md) was seen; this plan is committed before any planted score.

A failed gain means little unless the method can find an effect of known size. Keep the
663 rows, features, folds and both losses of `partner-loss.py`. Change only the target.

- **Follow the change:** add `b × (partner log change − its mean)` to the target,
  b = 0.02, 0.05, 0.1, 0.2, 0.3, 0.5.
- **Match the opening:** in a random fraction f of starts, replace the target with
  log(partner's last opening / own last opening), f = 0.02, 0.05, 0.1, 0.2, 0.3, 0.5;
  20 random draws each. T-1215's features hold the partner's *change*, not its opening,
  so we expect it to miss this.
- **Same matching, one added feature:** repeat with that log ratio among the partner features.

Detection means all four primary conditions of the first plan, here with 199 shifts.
Report the share of draws detected. On the unplanted data, report the added feature once,
as exploratory: it was chosen after seeing the first result, on spent dates, and cannot
show that one whale responds to another (shared tempo would look the same).
