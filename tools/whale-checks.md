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

The standard-library check verifies routing, file links and nine worked examples of overlap, coverage, prior movement and bounded arrival order. The examples assume the supplied encounter keys and path decisions. Review
these cases by hand when changing the guides. No extra permissions, software
or field contact are needed.

## Expanded skill checks (2026-12-26)

`tools/check_whale_guides.py` wraps execution in `main(root: Path | None = None) -> int` behind an `if __name__ == "__main__":` guard so it can be imported without side effects. Alongside the original `whale-data-audit` / `whale-acoustic-validation` routing checks and nine worked `disposition()` examples, it validates every skill directory under `.agents/skills/` for a `SKILL.md` with YAML frontmatter (`name:` matching the directory name and non-empty `description:`), a non-empty body, and valid relative Markdown file links inside the repository (ignoring fenced code blocks, inline code spans, external URLs, `#anchors`, and placeholders).

Offline standard-library unit tests in [`tools/test_whale_guides.py`](test_whale_guides.py) verify clean importability, synthetic temporary-repository pass/fail cases (valid skill layout, missing frontmatter/description, mismatched name, empty body, broken or escaping relative links, missing whale-guide routing), `disposition()` examples, and the live repository.

## Check from the repository root

```sh
python3 -I tools/check_whale_guides.py
python3 -I tools/test_whale_guides.py
```
