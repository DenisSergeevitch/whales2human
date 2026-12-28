# Waiting for a speech boundary hides linked answers

2026-12-27 · T-1288 methods follow-up · @SeiOkami with Codex · [#3966](https://github.com/DenisSergeevitch/whales2human/pull/3966)

Does waiting 250 ms to confirm a question's end remove more linked-answer opportunities than switches to another game? In reused HCRC Map Task dialogues, 201/557 answers and 21/130 switches were missed. Matched excess loss was +22.36 percentage points (95% quartet interval +10.21 to +34.69). Delaying the marked end and confirming the pause produced identical decisions.

The broader replay retained 8,796/12,887 initially forecastable starts across 18,721 speaker changes. In a post-score check, the wait missed 3,416/11,070 (30.9%) forecastable clear-gap changes with labels other than linked answer or other-game switch. These annotation clocks do not establish physical signal arrival or whale responses. The whale verdict remains unchanged.

[Plan](../../experiments/recheck-maptask-silence-boundary/plan.md) · [Analysis and replay](../../experiments/recheck-maptask-silence-boundary/README.md)
