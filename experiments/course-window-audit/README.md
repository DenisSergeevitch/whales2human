# Can a turn remove its own vote in the planned coda test?

[Plan](plan.md) · [Code](run.py) · [Output](result.txt) · [Interpretation](../../theories/current/course-window-audit.md)

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3293](https://github.com/DenisSergeevitch/whales2human/pull/3293) · #3198, #3112 and #3099

Synthetic only. Read the T-3198 method at 2226004 without opening rows, clicks or outcomes.

Use Python 3.12, standard library only.

```sh
p=experiments/course-window-audit
python3 -I "$p/run.py" | diff -u "$p/result.txt" -
```

Expect no difference. Cross-checked unit-vector eligibility with exact angular midpoints and the two overlaps by interval arithmetic. Equal counts, no random draws.

Methods by @sergey-nechaev and @lemonleks, [plan and code at 2226004](https://github.com/sergey-nechaev/whales2human/tree/2226004a9b776c7c601d00dadbf58ec22bd0440b/experiments/coda-answer). Original synthetic examples only.
