#!/usr/bin/env python3
"""Do the files that lie in FOLDER survive rows.py and reread.py? Asked in the review of 26 December.

    python3 foreign_files.py                      some seconds, without the archive: two seconds of made-up sound come from the disk
    python3 foreign_files.py programs OLDER       the same for the rows.py and reread.py in the folder OLDER, such as those of commit 9e2046b5b
    python3 foreign_files.py archive FOLDER       17 real minutes, the one with most calls of each encounter, one minute of time on a fast line: are the strings those of near.csv, far.csv and second-near.csv, and does everything in FOLDER stay as it is?

foreign_files.txt holds the three outputs one after the other. Until that review both programs loaded each minute into a file with the number of their process as its name and removed it afterwards. A file of that name that somebody had there was lost.
So we put such files into FOLDER, with the numbers of this process and of its two workers, and some with other names. Then both programs read in four ways, once in this process and four times in the workers:
as it should be, with a wrong checksum, with a file that is no sound (its checksum is right), and with an address where nothing lies. After each way every byte has to be the same, and nothing may be left behind.
"""
import csv, hashlib, multiprocessing, os, pathlib, shutil, sys, tempfile
import numpy as np
import soundfile

HERE = pathlib.Path(__file__).resolve().parent; RATE = 500000
CLICKS = [.4, .6, .8, 1.]


def sound():
    """two seconds at two hydrophones: quiet noise and four clicks, each with a second pulse 3 ms later"""
    g = np.random.default_rng(0); x = g.normal(0, 30, (2 * RATE, 2)); t = np.arange(400) / RATE; pulse = np.exp(-((t - 4e-4) / 6e-5) ** 2) * np.sin(2 * np.pi * 9000 * t)
    for s in CLICKS:
        for late, high in ((0., 9000), (.003, 4000)): a = round((s + late) * RATE); x[a:a + 400] += high * pulse[:, None]
    return np.round(x).astype("int16")


def state(folder): return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "folder" for p in sorted(folder.rglob("*"))}


def tried(f, job):
    try: return len(f(job)[0] if f.__name__ == "read" else f(job))
    except Exception as e: return type(e).__name__


def both(a): f, job = a; return tried(f, job)


def made_up(programs):
    sys.path[:0] = [str(programs), str(HERE)]; import rows, reread
    print(f"Files of others in FOLDER: do they survive {'the programs of today' if programs == HERE else 'the programs in the folder ' + programs.name}?\n"); bad = 0
    with tempfile.TemporaryDirectory() as t:
        archive = pathlib.Path(t) / "archive"; archive.mkdir(); soundfile.write(archive / "minute.flac", sound(), RATE, subtype="PCM_16"); (archive / "text.flac").write_text("This is no sound.\n")
        rows.d.BUCKET = reread.ARCHIVE = archive.as_uri() + "/"; get = reread.urllib.request.urlretrieve; reread.urllib.request.urlretrieve = lambda url, path: get(url.replace("https://storage.googleapis.com/noaa-pifsc-bioacoustic/", reread.ARCHIVE), path)      # the older reread.py has its address inside
        right = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in archive.iterdir()}
        ways = (("as it should be", "minute.flac", right["minute.flac"]), ("a wrong checksum", "minute.flac", "0" * 64), ("no sound", "text.flac", right["text.flac"]), ("nothing there", "nowhere.flac", "0" * 64))
        for name, f, calls in (("rows.py", rows.read, [dict(encounter="made-up", start="0.4", at=np.array(CLICKS), ear=0, other=1, delay=0.)]), ("reread.py", reread.minute, [("made-up", "0.4", CLICKS, 0, 1, 0.)])):
            for way, file, digest in ways:
                with multiprocessing.get_context("fork").Pool(2) as pool:
                    numbers = [os.getpid(), *(p.pid for p in multiprocessing.active_children())]; folder = pathlib.Path(t) / "folder"; folder.mkdir(); (folder / "own notes").mkdir()
                    for n in [*(f"{p}{k}.flac" for k in numbers for p in ("", "again")), "minute.flac", "notes.txt", "own notes/minute.flac"]: (folder / n).write_text(f"This is {n}, and nobody may touch it.\n")
                    before = state(folder); job = (file, digest, calls, str(folder)); here = tried(f, job); there = pool.map(both, [(f, job)] * 4, chunksize=1)
                after = state(folder); harm = [w for w, x in (("LOST", any(n not in after for n in before)), ("CHANGED", any(after.get(n, before[n]) != before[n] for n in before)), ("LEFT BEHIND", any(n not in before for n in after))) if x]; bad += bool(harm)
                print(f"{name:10s} {way:17s} {'strings: ' + str(here) if isinstance(here, int) else here:20s} {'the same with workers' if set(there) == {here} else 'WITH WORKERS ' + str(there)}   {len(before)} files and folders of others: {'some ' + ' and '.join(harm) if harm else 'all the same, nothing left behind'}"); shutil.rmtree(folder)
    print(f"\n{'All survive.' if not bad else str(bad) + ' of 8 ways did harm.'}"); return bad


def both_real(a): f, job = a; return f.__name__, f(job)[0] if f.__name__ == "read" else f(job)


def archive(folder):
    """The minute with most calls of each encounter through both programs, two at a time."""
    sys.path[:0] = [str(HERE)]; import rows, reread
    by, _ = rows.d.minutes(); most = {}; second = reread.work(); sums = {pathlib.Path(r["file"]).stem: r for r in csv.DictReader(open(HERE / "recordings.csv"))}
    for f, C in sorted(by.items()):
        if len(C) > len(by.get(most.get(C[0]["encounter"]), ())): most[C[0]["encounter"]] = f
    files = sorted(most.values()); jobs = [(rows.read, (sums[f]["file"], sums[f]["sha256"], by[f], str(folder))) for f in files] + [(reread.minute, (sums[f]["file"], sums[f]["sha256"], second[f], str(folder))) for f in files]; before = state(folder)
    with multiprocessing.get_context("fork").Pool(2) as pool: got = pool.map(both_real, jobs, chunksize=1)
    same = [0, 0]
    for name, tables in (("read", {"near": "near.csv", "far": "far.csv"}), ("minute", {"near": "second-near.csv"})):
        old = {(end, r["encounter"], r["start"]): (r["row"], r["height"], r["tone"]) for end, t in tables.items() for r in csv.DictReader(open(HERE / t))}
        for o in (o for n, O in got if n == name for o in O if o[0] in tables): same[old[o[0], o[1], str(o[2])] != tuple(o[4:])] += 1
    after = state(folder); print(f"{len(files)} real minutes, one of each encounter, with {sum(len(by[f]) for f in files)} calls, through both programs: {same[0]} strings as in our tables, {same[1]} others. {len(before)} files and folders of others: {'all the same, nothing left behind' if after == before else 'NOT THE SAME'}"); return same[1] or after != before


if __name__ == "__main__":
    if sys.argv[1:2] == ["archive"]: sys.exit(bool(archive(pathlib.Path(sys.argv[2]))))
    sys.exit(bool(made_up(pathlib.Path(sys.argv[2]).resolve() if sys.argv[1:2] == ["programs"] else HERE)))
