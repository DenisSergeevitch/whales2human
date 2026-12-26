"""What can I do in ten minutes, or in an afternoon, so that a team outside gets something useful from our results?

    python3 -I tools/relations.py                            open steps, a few of each kind, the shortest first. With 'all': every one
    python3 -I tools/relations.py S06                        only those that concern a source of SOURCES.md
    python3 -I tools/relations.py experiments/mine/plan.md   or the sources that a page, plan or program names
    python3 -I tools/relations.py relations/X/Y.md           one offer: what is done, what is open
    python3 -I tools/relations.py cold relations/X/Y.md      for a cold reading: only what the team would see first
    python3 -I tools/relations.py use S06                    who used a source here and where they stumbled, the start of a use report
    python3 -I tools/relations.py seeds                      sources with known faults and no offer, the most used first
    python3 -I tools/relations.py score                      how far the offers are, and what came of them
    python3 -I tools/relations.py check                      are all pages in order?

How it works: relations/README.md. Read-only, no network, standard library only, Python 3.9 or later."""

import csv
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINES = ("Data", "For", "They say", "You can now", "Look here first", "Check it yourself", "One question", "Found by", "Made by", "Way", "Date", "Offered", "Came of it")
STEPS = {  # step: (minutes, what to do)
    "read": (10, "Start with 'cold PAGE', it shows only what the team would see first. Add OFFER/read-YOU.md: what is it, what would you do with it, where did you get stuck?"),
    "check": (45, "Count the key number again in a way of your own, and look whether the current version of their data still has it. Add OFFER/check-YOU.md."),
    "way": (30, "Fill the line 'Way' with two ways on which it reaches the team other than a plain letter: a program, an archive, a meeting. Link the rule or habit by which somebody reacts."),
    "scout": (45, "Fill the line 'They say': what do they themselves call missing in a paper, report or code page? At most 25 words, with link."),
    "choose": (30, "Fill the line 'You can now': one sentence, what they can do afterwards that they cannot do now. If there is nothing, say so and the page goes."),
    "make": (180, "Make the one thing to look at first and a five-minute check on their own file. Fill 'Look here first', 'Check it yourself' and 'Made by'."),
    "ask": (20, "Fill the line 'One question': a decision that only they can make, to be answered in one sentence. No request for data. Without a question nobody answers."),
    "mend": (60, "Somebody found that it does not hold or is not clear. Put it right and answer in the file of the objection, in a line that begins '**Mended.** @you, 2027-01-03:'."),
}
VERDICT = re.compile(r"\*\*(Holds|Does not hold|Clear|Not clear)\.\*\* @([A-Za-z0-9-]+), (\d{4}-\d\d-\d\d)")
CAME = ("Nothing yet", "Answer", "Corrected", "Used", "Declined")
HANDLE, DAY = re.compile(r"@([A-Za-z0-9-]+)"), re.compile(r"\d{4}-\d\d-\d\d")
SMALL = re.compile(r"^- \[ \] (\d+) min: (.+)$", re.MULTILINE)


def text(path):
    return path.read_text(encoding="utf-8")


def named(source, words):
    """Does a text name this source? S06 is not in S060 or XS06"""
    return re.search(rf"(?<![A-Za-z0-9-]){re.escape(source)}(?![A-Za-z0-9-])", words) is not None


class Offer:
    def __init__(self, root, path):
        self.path, self.name, self.team = path, path.relative_to(root).as_posix(), path.parent.name
        self.text = text(path)
        self.line = {k.strip(): v.strip() for k, v in re.findall(r"^\|([^|\n]+)\|(.*)\|[ \t]*$", self.text, re.MULTILINE) if k.strip() in LINES}
        self.small = [(int(m), what) for m, what in SMALL.findall(self.text)]
        self.files = sorted(path.with_suffix("").glob("*.md"))
        self.makers = {h.lower() for h in HANDLE.findall(self.line.get("Made by", ""))}
        self.made = max(DAY.findall(self.line.get("Made by", "")), default="")
        # a verdict counts for the version that it saw and until it is answered, and nobody judges what he made
        said = [(p.name.split("-")[0], *m.groups()) for p in self.files if (m := VERDICT.match(text(p))) and "\n**Mended.**" not in text(p)]
        self.asked = "/whales2human/issues/" in self.line.get("They say", "")
        self.said = [(kind, word, who.lower(), day) for kind, word, who, day in said if day >= self.made and who.lower() not in self.makers]

    def people(self, *words):
        return {who for _, word, who, _ in self.said if word in words}

    def steps(self):
        has, checked = self.line.get, self.people("Holds")
        if has("Came of it", "").startswith("Declined"):
            return []
        if not has("They say"):
            return ["scout"]
        if not has("You can now"):
            return ["choose"]
        if not (self.makers and has("Look here first") and has("Check it yourself")):
            return ["make"] + ["way"] * (not has("Way"))
        if self.people("Does not hold", "Not clear"):
            return ["mend"]
        if not has("One question"):
            return ["ask"]
        return ["read"] * (not self.people("Clear") - checked) + ["check"] * (not checked) + ["way"] * (not has("Way"))

    def ready(self):
        """Made by one, holds for a second, clear to a third, and there is a way"""
        return not self.steps() and not self.line.get("Offered") and not self.line.get("Came of it")

    def wrong(self):
        """What is not in order"""
        if tuple(self.line) != LINES:
            yield f"the lines of the table must be: {', '.join(LINES)}"
        for k in ("Data", "For", "Found by"):
            if not self.line.get(k):
                yield f"'{k}' is empty"
        if self.line.get("They say") and "](http" not in self.line["They say"]:
            yield "'They say' has no link"
        if any(link.startswith("#") or link.split("#")[0].split("/")[-1] == self.path.name for link in re.findall(r"\]\(([^)\s]+)", self.line.get("Look here first", ""))):
            yield "'Look here first' leads back to this page: who reads it cold needs a thing of its own"
        if self.makers and not self.made:
            yield "'Made by' has no date"
        if self.line.get("Offered") and not (self.people("Holds") and self.people("Clear") - self.people("Holds")):
            yield "offered, but not checked by a second and read cold by a third person"
        if self.line.get("Came of it") and not self.line["Came of it"].startswith(CAME):
            yield f"'Came of it' begins with one of: {', '.join(CAME)}"
        for p in self.files:
            m = VERDICT.match(text(p))
            if not m or p.name.lower() != f"{'check' if 'old' in m[1] else 'read'}-{m[2]}.md".lower():
                yield f"{p.name}: must be check-NAME.md or read-NAME.md and begin like '**Holds.** @NAME, 2027-01-03'"
        for p in (self.path, *self.files):
            if re.search(r"[\w.+-]+@[\w-]+\.\w{2,}", text(p)):
                yield f"{p.name}: a mail address, no private contacts here"


def offers(root):
    return [Offer(root, p) for p in sorted((root / "relations").glob("*/*.md"))]


def uses(root):
    """source -> pull requests and people of the use log in SOURCES.md, first and last day"""
    words = text(root / "SOURCES.md")
    ids = set(re.findall(r"^## (S[A-Z0-9-]+)\b", words, re.MULTILINE))
    log = words[words.index("## Use log") :]
    out = defaultdict(lambda: (set(), Counter(), set()))
    for day, by, rest in re.findall(r"^\| (\d{4}-\d\d-\d\d) \|([^|]*)\|(.*)$", log[: log.find("\n## ", 5)], re.MULTILINE):
        for s in set(re.findall(r"(?<![A-Za-z0-9-])S[A-Z0-9-]*[A-Z0-9]", rest)) & ids:
            out[s][0].update(re.findall(r"#(\d+)", by))
            out[s][1].update(set(HANDLE.findall(by)))
            out[s][2].add(day)
    return out


def faults(root):
    out = defaultdict(list)
    with open(root / "tools" / "known-faults.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            for s in r["sources"].split():
                out[s].append(r)
    return out


def use(root, source, found):
    """What the owner of a source could be told about its use here"""
    prs, people, days = uses(root)[source]
    if not prs:
        yield f"{source}: not in the use log of SOURCES.md"
        return
    yield f"{source}: {len(prs)} merged contributions by {len(people)} people cite it, {min(days)} to {max(days)}"
    yield "most often: " + ", ".join(f"@{h} {n}" for h, n in people.most_common(8))
    pages = [p.relative_to(root).as_posix() for p in sorted((root / "discoveries").glob("*.md")) if p.name != "README.md" and named(source, text(p))]
    yield f"findings that name it: {len(pages)}" + (": " + ", ".join(pages[:6]) if pages else "")
    some = faults(root).get(source, [])
    yield f"where people stumbled, {len(some)} known faults:"
    for r in some:
        yield f"  {r['fault']} What to do: {r['do']} ({r['evidence']}, {r['found_by']})"
    yield "offers: " + (", ".join(o.name for o in found if named(source, o.line.get("Data", ""))) or "none yet")


def seeds(root, found):
    """(uses, source, its faults) without an offer"""
    have, by = " ".join(o.line.get("Data", "") for o in found), uses(root)
    return sorted(((len(by[s][0]), s, rows) for s, rows in faults(root).items() if not named(s, have)), key=lambda v: (-v[0], v[1]))


def score(found):
    made = [o for o in found if o.made]
    yield f"{len(found)} offers, {len(made)} made, {sum(bool(o.people('Holds')) for o in made)} checked by somebody else, {sum(bool(o.people('Clear')) for o in made)} read cold, {sum(o.ready() for o in found)} ready, {sum(bool(o.line.get('Offered')) for o in found)} offered"
    yield f"people who judged what others made: {len({who for o in found for _, _, who, _ in o.said})}"
    count = Counter()
    for o in found:
        if o.line.get("Offered"):
            came = next((c for c in CAME if o.line.get("Came of it", "").startswith(c)), "Nothing yet")
            for k in ("Look here first", "Way"):
                count[k, o.line[k].split(":")[0], came] += 1
    for (line, kind, came), n in sorted(count.items()):
        yield f"  {line}, {kind}: {came} {n}"


def board(found, wanted=None, few=None):
    """The open steps, as lines, or a few of each kind. By lot among equals, or everybody who starts now takes the same one"""
    with_them = {o.team: o.name for o in found if o.line.get("Offered") and (o.line.get("Came of it") or "Nothing yet").startswith("Nothing yet")}
    no = {o.team for o in found if o.line.get("Came of it", "").startswith("Declined")}
    some = [o for o in found if (wanted is None or wanted(o)) and o.team not in no]
    todo = [(STEPS[s][0], s, o, STEPS[s][1]) for o in some for s in o.steps()] + [(m, "small", o, what) for o in some for m, what in o.small if not o.line.get("Offered")]
    once = [o for o in some if len(o.people("Holds")) == 1 and "mend" not in o.steps() and not o.line.get("Offered")]
    todo += [(STEPS["check"][0], "check", o, f"@{min(o.people('Holds'))} has checked it, a second one is welcome. {STEPS['check'][1]}") for o in once]
    shown = Counter()
    for minutes, step, o, what in sorted(todo, key=lambda v: (not v[2].asked, v[0], random.random())):
        shown[step] += 1
        if few is None or o.asked or shown[step] <= few:
            yield f"{minutes:4d} min  {step:6s} {o.name}" + ", a team has asked for it" * o.asked + f"\n          {what}"
    for o in some:
        if o.ready():
            wait = with_them.get(o.team)
            yield f"READY     {o.name}: " + (f"waits, {wait} is with this team" if wait else "a person decides on recipient and text, AGENTS.md says how")
    yield f"{len(todo)} steps are open" + (f", here are up to {few} of each kind, all of them with 'all'" if few else "") + ". How to go on: relations/README.md"


def main(args, root=ROOT):
    found = offers(root)
    first, last = (args + [""])[0], (args or [""])[-1]
    offer = next((o for o in found if last.endswith(o.name)), None)
    if first == "check":
        bad = [f"{o.name}: {w}" for o in found for w in o.wrong()]
        print(*bad or [f"{len(found)} offers, all in order"], sep="\n")
        return bool(bad)
    if first == "cold" and offer:
        print(offer.text.split("\n")[0], *(f"{k}: {offer.line.get(k) or 'nothing yet'}" for k in ("Look here first", "Check it yourself", "One question")), sep="\n\n")
        print(f"\nLinks count from {offer.team}/. Open only these. What is it? What would you do with it? Where did you get stuck? Write that down before you open {offer.name}.")
    elif first == "use" and len(args) == 2:
        print(*use(root, last, found), sep="\n")
    elif first == "seeds":
        for n, s, rows in seeds(root, found):
            print(f"{s}: used in {n} contributions, {len(rows)} known faults, no offer. First: {rows[0]['fault'][:120]} ({rows[0]['evidence']})")
    elif first == "score":
        print(*score(found), sep="\n")
    elif offer:
        print(*(f"{k}: {offer.line.get(k) or '-'}" for k in LINES), *(f"{kind}: {word}, @{who}, {day}" for kind, word, who, day in offer.said), "", sep="\n")
        print(*board(found, lambda o: o is offer), sep="\n")
    elif first in ("", "all"):
        print(*board(found, few=None if first else 3), sep="\n")
    elif len(args) == 1 and (root / first).is_file():
        words = text(root / first)
        print(*board(found, lambda o: any(named(s, words) for s in re.findall(r"\[(S[A-Z0-9-]+)\]", o.line.get("Data", "")))), sep="\n")
    elif len(args) == 1 and re.fullmatch(r"S[A-Z0-9-]+", first):
        print(*board(found, lambda o: named(first, o.line.get("Data", ""))), sep="\n")
    else:
        print(__doc__)
        return True
    return False


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
