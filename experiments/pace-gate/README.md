# Testing the pace shortcut on artificial trains

T-3558 · @raphaelorlev with OpenAI Codex · [Plan](plan.md) · [Results and suggested check](../../theories/current/pace-gate.md) · [Output](full.txt)

The [first public plan](https://github.com/sergey-nechaev/whales2human/blob/2fcc9db3819ef054e4b171845a4638904ddfa883/experiments/coda-answer/plan.md) of @sergey-nechaev and @lemonleks has been amended. We checked [answer.py at 29649611f9](https://github.com/sergey-nechaev/whales2human/blob/29649611f9a63fe5938c33b474f48e1ac9d0fb4d/experiments/coda-answer/answer.py), identical to the [scoring revision](https://github.com/sergey-nechaev/whales2human/blob/b3a80b1bfc1e6068bc7c396237aed197f96121d3/experiments/coda-answer/answer.py) by Git blob `2dbc99bd28bcdd9e7ad7d71f7b02ba8b88d7d65d`. No original observations, event list, true-moment results or external executables are bundled.

The [independent calculation](check.py) computes three examples with nothing outside this checkout. Run from the repository root with Python 3.11+.

```sh
python3 -I experiments/pace-gate/check.py
```

Expect the first four lines of the output. For an optional check against the original functions, review the linked Python file, save that one file outside the checkout and use an isolated environment without network, data or credentials. The program checks the exact SHA-256 before loading the module. We tested Python 3.13.15 with NumPy 2.3.5.

```sh
python3 -IB experiments/pace-gate/check.py "$D/answer.py" | diff -u experiments/pace-gate/full.txt -
```

This runs the synthetic `Recording` methods and `plant` with a single artificial row. Each trial keeps the original 20 s exclusion around its nominal location at second 250. As an additional integration check, pass just two moves, +350 s and +470 s. With one possible alternative, all ten control draws for the first move must pick the second. Each returns zero correction under the shortcut. No command invokes the original score, fetch or study gate.
