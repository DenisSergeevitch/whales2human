"""Check the bundled skills offline: names, descriptions, relative links and routing."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check_guides(root: Path = ROOT) -> None:
    """Verify bundled skills under root/.agents/skills: routing, frontmatter, and relative links."""
    root = Path(root).resolve()
    skills = root / ".agents" / "skills"
    entry = (skills / "autoresearch" / "SKILL.md").read_text(encoding="utf-8")
    for name in ("whale-data-audit", "whale-acoustic-validation"):
        if f"../{name}/SKILL.md" not in entry:
            raise ValueError(f"Check discovery for {name}")
    for folder in sorted(p for p in skills.iterdir() if p.is_dir()):
        name = folder.name
        text = (folder / "SKILL.md").read_text(encoding="utf-8")
        if not re.match(rf"---\nname: {re.escape(name)}\ndescription: +(?!\"\"|'')[^\s>|#]", text):
            raise ValueError(f"Check name and description of {name}")
        for path in sorted(folder.rglob("*.md")):
            for link in re.findall(r"\]\((?!https?:)([^)#]+)", path.read_text(encoding="utf-8")):
                target = (path.parent / link).resolve()
                if not target.is_relative_to(root) or not target.exists():
                    raise ValueError(f"Check {path.relative_to(root)} link {link}")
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


def check_examples() -> None:
    """Verify the nine worked split, coverage, movement, and arrival-order examples."""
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


def main() -> int:
    check_guides(ROOT)
    check_examples()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
