"""Offline checks for source_wear.py: python3 -I tools/test_source_wear.py"""
import contextlib, importlib.util, io, sys, tempfile, unittest
from pathlib import Path
spec = importlib.util.spec_from_file_location('source_wear', Path(__file__).with_name('source_wear.py'))
W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
row = '| 2026-12-21 | @a · [#{n}](https://github.com/x/y/pull/{n}) | [T](t.md) | Reuse {s} |\n'
LOG = '# S\n\n## S01 Old tables\n\n## S9N New sea\n\n## Use log\n\n| Date | Owner | R | Use |\n| --- | --- | --- | --- |\n' + ''.join(row.format(n=n, s='[S01](#s01-old-tables)') for n in range(1, 26)) + row.format(n=30, s='[S9N](#s9n-new-sea)') + '\n## Which recordings overlap\n\n' + row.format(n=31, s='[S9N](#s9n-new-sea)')

class Wear(unittest.TestCase):
    def run_on(self, *a):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'SOURCES.md').write_text(LOG); (Path(d) / 'plan.md').write_text('Data: [S01](x) and S9N.')
            root, argv = W.ROOT, sys.argv; W.ROOT = Path(d); sys.argv = ['x', *(str(Path(d) / x) if x == 'plan.md' else x for x in a)]
            out = io.StringIO()
            try:
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out): return W.main(), out.getvalue()
            finally: W.ROOT, sys.argv = root, argv
    def test_only_the_use_log_counts(self): self.assertEqual((len(W.use_log(LOG)), W.use_log(LOG)[30]), (26, {'S9N'}))
    def test_ids_with_two_hyphens(self):
        """#503 and #624 were counted without a recording because S-AZORES-ECHO was cut at its second hyphen."""
        link = '[S-AZORES-ECHO](#s-azores-echo-surface-returns-and-pressure)'
        head = '## S-AZORES Other tags\n\n## S-AZORES-ECHO Surface returns and pressure\n\n## S-Schulz-2008\n\n## Use log\n\n'
        got = W.use_log(head + row.format(n=503, s=link) + row.format(n=624, s=link) + row.format(n=7, s='[x](SOURCES.md#s-azores-other-tags)') + row.format(n=8, s='[S-Schulz-2008]') + row.format(n=9, s='[a](#s-azoresque) [S-AZORES-NONE]'))
        self.assertEqual(got, {503: {'S-AZORES-ECHO'}, 624: {'S-AZORES-ECHO'}, 7: {'S-AZORES'}, 8: {'S-SCHULZ-2008'}, 9: set()})
    def test_table_has_the_recording_of_503_and_624(self):
        T = {r['pr']: r for r in W.csv.DictReader(W.TABLE.read_text().splitlines())}
        self.assertEqual([(T[n]['recordings'], T[n]['least_recording']) for n in ('503', '624')], [('1', '0'), ('1', '2')])
    def test_uses_and_kind(self): c, o = self.run_on('S01', 'S9N'); self.assertEqual(c, 0); self.assertIn('25 earlier uses  recording   S01', o); self.assertIn('1 earlier uses  not sorted  S9N', o)
    def test_inside_groups_ignores_a_gap_between_groups(self): self.assertEqual(W.inside([(9, 90, 1, 10), (1, 10, 9, 90)]), 1)
    def test_words_like_sha_256_are_no_source(self): self.assertEqual(self.run_on('SHA-256')[0], 2)
    def test_plan_file(self): c, o = self.run_on('plan.md'); self.assertEqual(c, 0); self.assertIn('S9N', o); self.assertIn('S01', o)
    def test_unknown(self): self.assertEqual(self.run_on('S77')[0], 2)
    def test_fisher(self): self.assertAlmostEqual(W.fisher(3, 4, 1, 4), 0.4857142857)

if __name__ == '__main__': unittest.main()
