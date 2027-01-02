"""The frame: every dated row of LOG.md at one commit of main that prints a chance value (p). rows.py [folder] writes rows.txt there, three parts for the readers, and prints the count.
Run in a clone that holds the commit."""
import hashlib
import re
import subprocess
import sys

COMMIT = "e9074216d"
P = re.compile(r"(?<![\w.])[pP]\s*(?:\(?one-sided\)?|\(?two-sided\)?|was|of|is)?\s*[=<≤>≥]?\s*0?\.\d+")


def frame():
    text = subprocess.run(["git", "show", COMMIT + ":LOG.md"], capture_output=True, text=True, check=True).stdout
    return [x for x in text.split("\n") if re.match(r"\| 20\d\d-", x) and P.search(x)]


if __name__ == "__main__":
    r = frame()
    print(len(r), "rows, SHA-256", hashlib.sha256("\n".join(r).encode()).hexdigest())
    if len(sys.argv) > 1:
        for k in range(3):
            with open(f"{sys.argv[1]}/part{k + 1}.txt", "w") as f:
                f.write("\n\n".join(f"ROW {i}\n{x}" for i, x in enumerate(r) if i % 3 == k))
