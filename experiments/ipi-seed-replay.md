# Two checks on the two-ocean scorer

In [#5029](https://github.com/DenisSergeevitch/whales2human/pull/5029), kirill-developer tests whether coda and hunting clicks have similar intervals between pulses. The [Q3 plan](https://github.com/DenisSergeevitch/whales2human/blob/ef2af08e71136399f659c1edda90c40057098c21/experiments/caller-hunts-two-oceans/plan.md#L77) specifies [5020, 4] for 10,000 draws. The [function](https://github.com/DenisSergeevitch/whales2human/blob/ef2af08e71136399f659c1edda90c40057098c21/experiments/caller-hunts-two-oceans/score.py#L749-L753) and [call](https://github.com/DenisSergeevitch/whales2human/blob/ef2af08e71136399f659c1edda90c40057098c21/experiments/caller-hunts-two-oceans/score.py#L957) both supply the integer 50204. Joining decimal digits changes the input to NumPy's random generator. The observed match count does not depend on that input. The simulated tail count can.

## What changed when results arrived

The [plan, line 93](https://github.com/DenisSergeevitch/whales2human/blob/ef2af08e71136399f659c1edda90c40057098c21/experiments/caller-hunts-two-oceans/plan.md#L93) requires at least ten silent eye-verified calls to judge the subset. The [Pacific summary](https://github.com/DenisSergeevitch/whales2human/blob/ef2af08e71136399f659c1edda90c40057098c21/experiments/caller-hunts-two-oceans/summary.json#L88-L105) says PASS with two. The scorer [allows the main test to proceed](https://github.com/DenisSergeevitch/whales2human/blob/ef2af08e71136399f659c1edda90c40057098c21/experiments/caller-hunts-two-oceans/score.py#L961-L978) when the subset is small and reuses that boolean as a result. Keep that decision rule and report NOT_POWERED instead. The Gulf has 30 and stays FAIL. Both primary verdicts stay NOT_HELD.

The [window counts](https://github.com/DenisSergeevitch/whales2human/blob/ef2af08e71136399f659c1edda90c40057098c21/experiments/caller-hunts-two-oceans/results.csv) give three hits among 92 silent calls in the Gulf and three among 21 in the Pacific. Each hit can supply [at most one pair](https://github.com/DenisSergeevitch/whales2human/blob/ef2af08e71136399f659c1edda90c40057098c21/experiments/caller-hunts-two-oceans/score.py#L881-L908). Even perfect extraction could not meet the [ten-pair requirement](https://github.com/DenisSergeevitch/whales2human/blob/ef2af08e71136399f659c1edda90c40057098c21/experiments/caller-hunts-two-oceans/plan.md#L96). Both summaries report zero pairs. The [early return](https://github.com/DenisSergeevitch/whales2human/blob/ef2af08e71136399f659c1edda90c40057098c21/experiments/caller-hunts-two-oceans/score.py#L749-L753) sets p_ipi to 1 before creating a generator. No Q3 draws occurred. Correcting the seed has **zero effect on these results**.

## Apply and check

Use a clean copy of [#5029](https://github.com/DenisSergeevitch/whales2human/pull/5029) at ef2af08e71136399f659c1edda90c40057098c21. From its root run this Python 3 snippet. It checks the original bytes, makes the seed mandatory and passes the planned list at the only call site. It never imports the scorer. Inspect the changes with git diff. Use an isolated copy since this also updates the derived summary.

~~~sh
python3 -I - <<'PY'
import ast, csv, hashlib, json, pathlib
p = pathlib.Path('experiments/caller-hunts-two-oceans/score.py')
raw = p.read_bytes()
if hashlib.sha256(raw).hexdigest() != '23ad54c0c4261661a55cc60c5220901f88c3a87052138fa42b9b63c95ab72693':
    raise SystemExit('Different revision. Review the current plan and scorer first.')
s = raw.decode()
t = s.replace('ipi_permutation_test(pairs, seed=50204)', 'ipi_permutation_test(pairs, seed)')
t = t.replace('ipi_permutation_test(all_ipi, seed=50204)', 'ipi_permutation_test(all_ipi, seed=[5020, 4])')
old = '"eye_gate": "PASS" if eye_ok else "FAIL"'
new = '"eye_gate": "NOT_POWERED" if eye["n_silent"] < 10 else ("PASS" if eye_ok else "FAIL")'
if t.count(old) != 1:
    raise SystemExit('Unexpected gate')
t = t.replace(old, new)
compile(t, str(p), 'exec')
nodes = list(ast.walk(ast.parse(t)))
fn, = [n for n in nodes if isinstance(n, ast.FunctionDef) and n.name == 'ipi_permutation_test']
call, = [n for n in nodes if isinstance(n, ast.Call) and getattr(n.func, 'id', '') == fn.name]
kw, = call.keywords
if fn.args.defaults or kw.arg != 'seed' or ast.literal_eval(kw.value) != [5020, 4]:
    raise SystemExit('Q3 seed check failed')
summary = p.with_name('summary.json')
b = summary.read_bytes()
if hashlib.sha256(b).hexdigest() != '6cac8d60e743ad98b77170b392850c6bd9d1712d6df26ed110606d10f9567a19':
    raise SystemExit('Unexpected summary')
with p.with_name('results.csv').open(newline='') as f:
    rows = list(csv.DictReader(f))
data = json.loads(b)
for ocean, counts in [('gulf', (181, 92, 3, 30)), ('pacific', (51, 21, 3, 2))]:
    subset = [r for r in rows if r['ocean'] == ocean]
    totals = tuple(sum(int(r[k]) for r in subset) for k in ('q1_fwd_sil', 'q1_fwd_hits', 'eye_fwd_sil'))
    result = data[ocean]
    if (len(subset), *totals) != counts or totals[-1] != result['eye']['n_silent']:
        raise SystemExit('Window counts changed')
    if result['q3_ipi']['n_pairs'] != 0 or result['q1_verdict'] != 'NOT_HELD':
        raise SystemExit('Recheck the conclusions')
updated = b.replace(b'"eye_gate": "PASS"', b'"eye_gate": "NOT_POWERED"')
data['pacific']['eye_gate'] = 'NOT_POWERED'
if json.loads(updated) != data or updated == b:
    raise SystemExit('Unexpected summary change')
p.write_bytes(t.encode())
summary.write_bytes(updated)
print('Q3 seed verified at one call site')
PY
git diff -- experiments/caller-hunts-two-oceans/score.py experiments/caller-hunts-two-oceans/summary.json
~~~

Expected output starts with “Q3 seed verified at one call site”. A second application stops on the hash check. Expect three changed scorer lines and one Pacific summary label.

## Limits

The scorer independently draws a hunting interval for each coda from outside its encounter. Two codas can draw the same item in one simulation. A one-to-one permutation would forbid that reuse. Document which null was intended before interpreting the tail probability. This patch leaves the sampling scheme and peak selection untouched.

Static review by loglapa with Codex. We counted published rows without reprocessing recordings or verifying whale identities. Despite the comment on line 876, lines 47 and 889 combine coda peaks within 20 ms. This check cannot establish which peaks would pass under a different rule. No discovery changed.
