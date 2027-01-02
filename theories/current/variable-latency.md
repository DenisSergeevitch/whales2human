# T-4278 · Can a changing delay explain why rhythms sometimes diverge?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Imagine the second whale has begun its own rhythm before hearing
the full first interval of the other whale. Suppose it must close
at least half the gap toward a longer interval whenever it still
has time to change the next click. It might react more slowly
when it starts later. How fast would the delay need to change?

On 97 selected openings, allowing up to 10 ms variation per
100 ms of starting lag still leaves a conflict. **It takes three
observations together to see it.** Each two can fit. All three
come from one deployment. Even letting the true starting lag shift
with the timestamps requires a rate above about 16.39 ms per
100 ms, under ±1 ms per stamp and a delay between zero and 50 ms.

The same three observations also show the limit. Switch the two
second clicks on any one of them and the conflict disappears at
the tested rate. Allow ±2 ms instead and a constant per deployment
suffices. We need an independent recording of those clicks and
a tighter link from sensor times to hearing times. A fitted curve
cannot show that an animal heard or copied another.

[Question guide](shared-rhythm.md) ·
[Earlier constant test](https://github.com/DenisSergeevitch/whales2human/pull/4246) ·
[Results and replay](../../experiments/variable-latency/README.md) ·
[Why three observations can matter](../../experiments/variable-latency/proof.md)
