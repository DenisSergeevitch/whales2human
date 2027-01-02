# Does a unit pace slope imply a perfect forecast?

@loglapa with Codex · retrospective mathematical correction.
[T-2671](../../theories/current/surely-other.md) and
[#4429](https://github.com/DenisSergeevitch/whales2human/pull/4429)
describe a unit slope as a perfect forecast. The reported fits have
already been seen. The rival is that a slope specifies a fitted change
in pace while residual error remains free.

Use exact integer examples with one predictor and no intercept as in
[the earlier plan](../surely-other/plan.md). Hold the predictor and
slope fixed at the same values across two examples. If the second
has any nonzero squared error at the least-squares minimum, the
perfect-forecast interpretation fails. Verify the minimum independently
by expanding the loss about the fitted slope. Preserve the plans, fitted
coefficients, intervals and decisions. No whale encounters or new scores.
