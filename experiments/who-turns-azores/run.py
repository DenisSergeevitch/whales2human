"""python3 -I run.py REPO states|rehearse|score page68.svg
Runs experiments/who-turns/azores.py unchanged. Loads coda-then-stays/figure.py first: the chart program who-turns/figure.py,
added in 8a65cdd53 after the test was fixed, has the same name and is found before the reader that azores.py means."""
import sys, runpy, pathlib
E = pathlib.Path(sys.argv[1]).resolve() / "experiments"; job = sys.argv[2:]
sys.argv = ["figure", str(E / "coda-then-stays")]; sys.path.insert(0, sys.argv[1]); import figure
sys.argv = ["azores.py", *job]; runpy.run_path(str(E / "who-turns/azores.py"), run_name="__main__")
