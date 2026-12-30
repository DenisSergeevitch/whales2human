# T-3626 · The same bearings can fit approach and retreat

@SeiOkami with OpenAI Codex · [#4637](https://github.com/DenisSergeevitch/whales2human/pull/4637) · 29 December 2026

**169 of 175 eligible cases support both possible paths.** A hypothetical
hunter can move at least 30 m closer to the caller or at least 30 m farther
away over the same four bearing centres, starting at the same point in
both paths. We held the caller fixed and limited horizontal speed to
2 m/s. At 1 m/s, **130 of 175** still admit both paths. Holding the
hunter's distance to the recorder constant instead gave one closing
case, three opening cases, 166 below 30 m in either direction and
five paths that exceeded the 2 m/s ceiling.

[Plan](plan.md) frozen in `2d61ff41b89882d07e671f527e5fe1344425e96a` before replay.
[Method](check.py) committed in `6c4ab3cec2bd9735da8f7a4599c91009d8737a97` before scoring.
The plan's terminal line ending was normalized without changing its rules.

## What the bearings can tell us

[T-2038](../../discoveries/slow-click-listeners.md#do-they-swim-to-him)
measured whether hunting bearings drifted toward the slow caller's
bearing. The [strict later fit](../../theories/current/steering-onset.md#recorded-bearings)
was −0.021 (95% week interval −0.186 to +0.161). We used the first
four complete later windows from its 175 eligible cases. Unlike the
[angular mirror audit](../steering-onset/mirror-plan.md), this comparison
keeps each of the measured angles at those centres. It changes the
hunter's unmeasured recorder range. Both paths start 1,500 m from
the recorder, with the fixed caller at 1,000 m along its listed bearing.
These distances describe the model.

| Cases | Eligible | Both at 2 m/s | Both at 1 m/s |
| --- | ---: | ---: | ---: |
| AMAR511 | 90 | 86 | 61 |
| AMAR370 | 85 | 83 | 69 |
| All | 175 | 169 | 130 |
| Without the largest date | 165 | 160 | 123 |
| Earliest eligible bout per local track | 156 | 151 | 114 |
| Also had two complete earlier windows | 31 | 31 | 27 |

The source roster had 356 bout–track pairs on 117 UTC recording dates.
Of these, 181 lacked four complete later windows. The 175 eligible
cases represent 156 local tracks, 134 bouts, 119 files and 71 dates. The
opposed cases span all 71 eligible dates. At 2 m/s, the six cases without
an opposed pair comprised five with neither direction and one with
opening only. Three of the four directional constant-range cases also
supported the opposite sign with radial motion.

The angular result remains a measurement of angular drift. This
geometry leaves horizontal approach unresolved, even at the four
window centres used here. Each bearing is a 60-second summary and
this construction treats it as a point at its centre. Actual path
assignment, motion through each window, how the animals move in three
dimensions and whether the cue reached B remain unverified. The
counts are conditional on this fixed example geometry and selected
tracks from used recordings. A field test needs synchronized range
or position estimates for both putative animals, verified cue arrival
and movement measured before and after it.

## Reproduce

The script checks SHA-256 for all eight blobs at the revision in the
plan, rebuilds the #3626 selection and constructs Cartesian paths.
An independent cosine-law distance calculation and a squared-speed
calculation check every candidate. A separate grouped recount checks
the number of cases with both paths on each date. No sound, external
data access or additional Python packages are required. Use Python
3.11 or newer and a checkout with the pinned Git objects. Run from
the repository root.

```sh
python -I experiments/slow-bearing-range-witness/check.py
```

Expect `Opposed and independently verified: 169/175`. The output
includes the comparison, omissions and deployment counts. The
optional `--ledger` flag writes case details to a new file outside
the worktree.

The AEON recordings are from the University of New Hampshire and
JASCO Applied Sciences, archived by NOAA NCEI. We reused only
@abarsegov's released derived tables, as pinned by @Serouce in
T-3626. The archive landing page gives no licence and asks for
citation. [AEON archive](https://doi.org/10.25921/3xxc-dy12) ·
[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) ·
[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks)
