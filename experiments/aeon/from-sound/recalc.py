"""Shared by the check.py of the three rebuilds from the sound (#2233, #2559, #2122).

Copies the programs and tables of a folder into a temporary folder, runs the programs there
unchanged, reads the numbers out of what they print, and sets them beside the posted ones."""
import concurrent.futures as cf, difflib, gzip, hashlib, os, pathlib, re, shutil, subprocess, sys, tempfile, time

REPO = pathlib.Path(__file__).resolve().parents[3]
COMMIT = '37ed488e8dc3d14b4b2a24a8f736e6189e091b0d'
NUMBER = r'([-+]?\d[\d,]*(?:\.\d+)?)'


def lines(path):
    data = path.read_bytes()
    return (gzip.decompress(data) if path.suffix == '.gz' else data).decode().replace('\r', '').splitlines()


class Check:
    def __init__(self, here, title):
        self.here, self.title = pathlib.Path(here).resolve().parent, title
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix='from-sound-'))
        self.w, self.text, self.shown = self.tmp / 'work' / 'here', {}, []
        self.ok = self.bad = 0
        self.start = time.time()
        self.w.mkdir(parents=True)

    # ---- setting up
    def project(self, sums):
        """the project's own tables, each checked against the SHA-256 of the day of the rebuild"""
        for name, want in sums.items():
            src, dst = REPO / 'experiments' / name, self.tmp / 'repo' / 'experiments' / name
            if hashlib.sha256(src.read_bytes()).hexdigest() != want:
                self.stop(f'experiments/{name} is no longer the file we compared with. Take it from commit {COMMIT}.')
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)

    def copy(self, *names, into='.'):
        (self.w / into).mkdir(exist_ok=True)
        for n in names:
            shutil.copyfile(self.here / n, self.w / into / pathlib.Path(n).name)

    def unpack(self, table, name):
        """a table of several runs: the first column names the run, the rest is the file as the programs read it"""
        head, *body = lines(self.here / table)
        out = {}
        for line in body:
            run, rest = line.split(',', 1)
            out.setdefault(run, [head.split(',', 1)[1]]).append(rest)
        for run, text in out.items():
            (self.w / name.format(run)).write_text('\n'.join(text) + '\n')

    # ---- running
    def run(self, jobs, workers=4):
        """jobs: {name of the output: arguments for python}"""
        env = {**os.environ, 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'PYTHONHASHSEED': '0', 'PYTHONDONTWRITEBYTECODE': '1'}

        def one(item):
            name, args = item
            r = subprocess.run([sys.executable, *args], cwd=self.w, env=env, capture_output=True, text=True)
            return name, args, r
        with cf.ThreadPoolExecutor(min(workers, os.cpu_count() or 1)) as pool:
            for name, args, r in pool.map(one, jobs.items()):
                if r.returncode:
                    self.stop(f'{" ".join(args)[:80]} failed:\n{r.stderr[-1500:]}')
                self.text[name] = r.stdout

    # ---- reading and comparing
    def get(self, output, pattern, after=''):
        """numbers at every N of the pattern, at the first place where it fits (after the words `after`);
        blanks fit any white space, ... any text on the line"""
        p = ''.join(NUMBER if t == 'N' else '.*?' if '...' in t else r'\s+' if t.isspace() else re.escape(t)
                    for t in re.split(r'(\s*\.\.\.\s*|(?<![A-Za-wyz])N(?![A-Za-z])|\s+)', pattern) if t)
        text = self.text[output]
        m = re.search(p, text[text.index(after):]) if after in text else None
        if not m:
            self.stop(f'no line like "{pattern}" in the output {output}')
        return [float(x.replace(',', '')) for x in m.groups()]

    def section(self, name):
        self.shown.append(f'\n{name}')

    def item(self, label, posted, *found):
        """posted: the words of the post. found: the recalculated numbers in the same order, or where to read them: (output, pattern, after)"""
        got = [v for f in found for v in (self.get(*f) if isinstance(f, tuple) else f if isinstance(f, list) else [f])]
        want = re.findall(NUMBER, posted.replace('\u2212', '-'))
        good = len(got) == len(want)
        for a, b in zip(want, got):
            step = 10.0 ** -len(a.partition('.')[2])
            good &= abs(float(a.replace(',', '')) - b) <= step / 2 + 1e-9
        self.ok, self.bad = self.ok + good, self.bad + (not good)
        self.shown.append(f'{"ok " if good else "NO "} {label}: posted {posted} | recalculated {" ".join(f"{v:.5g}" for v in got)}')

    def note(self, text):
        self.shown.append(text)

    def stop(self, why):
        shutil.rmtree(self.tmp, ignore_errors=True)
        sys.exit(f'STOPPED: {why}')

    def finish(self, not_here):
        full = '\n\n'.join(f'######## {n}\n{t.rstrip()}' for n, t in self.text.items()) + '\n'
        full = re.sub(r'[ \t]+$', '', full, flags=re.M)
        self.shown.append('\nPosted, but not recalculated here')
        self.shown += [f'--  {t}' for t in not_here]
        end = f'{self.ok} of {self.ok + self.bad} posted lines come out of the committed tables, {len(not_here)} are listed as not recalculated.'
        self.shown.append('\n' + ('ALL AGREE: ' if not self.bad else f'{self.bad} DO NOT AGREE: ') + end)
        report = self.title + '\n' + '\n'.join(self.shown) + '\n'
        print(report)
        if '--write' in sys.argv:
            (self.here / 'output.txt').write_text(report)
            (self.here / 'programs-output.txt').write_text(full)
        saved = self.here / 'programs-output.txt'
        if saved.exists():
            n = sum(d[0] in '+-' and d[:3] not in ('+++', '---') for d in difflib.unified_diff(saved.read_text().splitlines(), full.splitlines(), lineterm='', n=0))
            print('What the programs printed is', 'the same as in programs-output.txt.' if not n else f'different from programs-output.txt in {n} lines (other versions of numpy can do that).', end=' ')
        print(f'{time.time() - self.start:.0f} s.')
        shutil.rmtree(self.tmp, ignore_errors=True)
        sys.exit(bool(self.bad))
