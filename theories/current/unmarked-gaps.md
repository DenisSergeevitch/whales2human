# Can start times alone reveal opposite switching regimes?

T-4102 · [#4102](https://github.com/DenisSergeevitch/whales2human/pull/4102)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**In a two-role model, even when every caller label is missing,
times alone can sometimes require both a tendency to change role
and a tendency to repeat.** The conclusion concerns exact probability
laws. We have no such finding in whale recordings.

## Why missed starts can make a clock informative

Suppose true calls are three seconds apart throughout. A recorder
always detects one role and detects the other half the time. The
next recorded gap now depends on which role comes next. In an
[example](../../experiments/unmarked-gaps/limits.md), three quarters
of the windows favour repetition and one quarter favour switching.
A shift of one second either way at each timestamp flips both signs
estimated by a naive ratio of adjacent covariances.

Instead compare a gap with the one after it. Use products of these
differences with **no shared timestamp**. A matrix from three such
averages forces both signs even though each average is positive.
Allowing different gap lengths on switches one way and the other
defeats this rule. A product of **four** differences removes that
assumption in the model. The same artificial false alarm then disappears.

## If the detector favours a change over a repeat

For one regime a [separate calculation](../../experiments/unmarked-gaps/common.md)
allows this preference when an independent count gives the registration
fraction and a common conditional mean applies to all transition times.
Three nonoverlapping clock moments then suffice under rank conditions.
In two synthetic models with the same registration fraction 5/12, the
same marginal iid interval law and identical reported times and roles
in distribution, the true eigenvalues are −3/10 and +2/15. The second
model violates the common conditional mean. A calibration of the
average alone cannot validate a choice between observation laws.

## Why a biological reading would be premature

* The two roles are a modeling choice. One caller with changing internal
  states can produce the same timestamps. No caller attribution or
  communication follows from the test.
* Each regime must remain stable inside an independently selected
  window. Registration may depend on the arriving role. Dependence
  on the preceding role too permits identical timestamps and registered
  roles with opposite true signs. See the [complete-law example](../../experiments/unmarked-gaps/limits.md#the-stronger-rule-can-also-fail-if-registration-changes).
* Timestamp errors must preserve order and be independent across
  starts. Clock changes, overlapping windows, shared paths, merged
  detections or an additional source can invalidate the calculation.
* The simple bounded test has a prohibitively high sufficient sample
  size. First check the sign and precision on reference event streams
  with independently known transitions, measured clock errors and
  controlled omissions. Hold out entire encounters. Compare to a
  single caller with two activity states and to transition-specific
  omissions. Keep any disagreements.

[Plans and replay](../../experiments/unmarked-gaps/README.md) ·
[Proof](../../experiments/unmarked-gaps/proof.md) ·
[Sources and credit](../../SOURCES.md#s4102m-unmarked-gaps)
