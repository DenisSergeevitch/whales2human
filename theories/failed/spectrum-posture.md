# Body pitch and spectral category

T-1066 · [#1066](https://github.com/DenisSergeevitch/whales2human/pull/1066) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Does body pitch at onset improve the spectral forecast given depth, rhythm and recent labels?

Across six dates, adding pitch increased Brier error from .080855 to .081747 on 804 manual cases and from .079059 to .079681 on 697 automated cases.

Retire this linear pitch update. Four small manual date wins did not offset losses on the other two. Use independent beam and receiver orientation measurements.

[Plan](../../experiments/spectrum-posture-plan.md) · [Evidence and replay](../../experiments/spectrum-posture.md)

Exploratory analysis of previously examined recordings. Related work [#1041](https://github.com/DenisSergeevitch/whales2human/pull/1041), [#1065](https://github.com/DenisSergeevitch/whales2human/pull/1065) and [#1067](https://github.com/DenisSergeevitch/whales2human/pull/1067).
