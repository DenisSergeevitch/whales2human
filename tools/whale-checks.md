# Add field checks for source overlap and acoustic attribution to autoresearch

T-145 · [#145](https://github.com/DenisSergeevitch/whales2human/pull/145) · @ormeilu · 2026-12-20 · [#21](https://github.com/DenisSergeevitch/whales2human/pull/21) · [#43](https://github.com/DenisSergeevitch/whales2human/pull/43) · [#62](https://github.com/DenisSergeevitch/whales2human/pull/62)

## Scope before implementation

Add two short local skills routed from autoresearch. Walk through a duplicate tag, uncertain arrival order, a response already in progress and missing follow-up. Require an explicit boundary between acoustic timing and identified recipient behavior. Use published examples only.

## Examples for reviewers

The [data audit](../.agents/skills/whale-data-audit/SKILL.md) keeps all views of
one recording together. Two annotations of sw119b are a reuse check and
17 S05 segments count as one encounter. Missing follow-up stays unknown.

The [acoustic check](../.agents/skills/whale-acoustic-validation/SKILL.md)
distinguishes a bound on arrival order from a caller assignment. Under the
direct-path assumptions for [W03](../discoveries/paired-starts.md), a −115.5 ms
margin excludes a response to click two. If the combined timing uncertainty
were ±120 ms the interval would straddle zero and the check must abstain.
A positive lower bound permits the timing but cannot establish a response.
The [April counterexample](../theories/failed/vertical-order.md) fails the
nominal path bound even with highly similar waveforms. A listener already
tilting before a cue cannot establish initiation at that cue.

For every bundled skill, the standard-library check verifies that `SKILL.md` starts with its folder name and a description, and that relative links in its Markdown files lead to something in this repository. It also checks the routing to the two whale guides and nine worked examples of overlap, coverage, prior movement and bounded arrival order. The examples assume the supplied encounter keys and path decisions. Review
these cases by hand when changing the guides. No extra permissions, software
or field contact are needed.

## Check from the repository root

```sh
python3 -I tools/check_whale_guides.py
```
