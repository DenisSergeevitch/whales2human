"""Check routing and relative references of the two whale guides offline."""

import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
skills = root / ".agents" / "skills"
entry = (skills / "autoresearch" / "SKILL.md").read_text()
for name in ("whale-data-audit", "whale-acoustic-validation"):
    path = skills / name / "SKILL.md"
    text = path.read_text()
    if (
        not text.startswith(f"---\nname: {name}\ndescription: ")
        or f"../{name}/SKILL.md" not in entry
    ):
        raise ValueError(f"Check discovery for {name}")
    for link in re.findall(r"\]\(([^)#]+)", text):
        target = (path.parent / link).resolve()
        if not target.is_relative_to(root) or not target.exists():
            raise ValueError(f"Check {name} link {link}")
    print(name, "OK")


def disposition(
    train, test, margin_ms, error_ms, *, direct=True, covered=True, underway=False
):
    """Apply the guide examples to known encounter keys and bounded times."""
    if not train or not test or train & test:
        return "unresolved split"
    if not covered:
        return "unknown follow-up"
    if underway:
        return "already moving"
    if not direct:
        return "unverified path"
    if margin_ms + error_ms < 0:
        return "too early"
    if margin_ms - error_ms <= 0:
        return "uncertain order"
    return "timing possible"


# Here both annotation views of sw119b have the same encounter key.
for test, margin, error, flags, expected in [
    ({"119"}, 100, 5, {}, "unresolved split"),
    (set(), 100, 5, {}, "unresolved split"),
    ({"other"}, 100, 5, {"covered": False}, "unknown follow-up"),
    ({"other"}, 100, 5, {"underway": True}, "already moving"),
    ({"other"}, -115.5, 0, {"direct": False}, "unverified path"),
    ({"other"}, -115.5, 0, {}, "too early"),
    ({"other"}, -115.5, 120, {}, "uncertain order"),
    ({"other"}, 5, 5, {}, "uncertain order"),
    ({"other"}, 100, 5, {}, "timing possible"),
]:
    if disposition({"119"}, test, margin, error, **flags) != expected:
        raise ValueError(f"Check guide example: {expected}")
print("Nine split, coverage and clock examples OK")
