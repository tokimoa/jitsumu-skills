from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def test_catalog_and_examples():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    examples = (ROOT / "docs/examples.md").read_text(encoding="utf-8")
    folders = {p.name for p in (ROOT / "skills").iterdir() if p.is_dir()}
    assert folders == set(re.findall(r"\$([a-z-]+-ja)", examples))
    for name in folders:
        path = ROOT / "skills" / name / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        assert text.startswith("---\n")
        _, header, body = text.split("---", 2)
        fields = dict(line.split(": ", 1) for line in header.strip().splitlines())
        assert fields["name"] == name and fields["description"].strip()
        assert body.strip() and path.relative_to(ROOT).as_posix() in readme
        if "reference.md" in body:
            assert path.with_name("reference.md").is_file()


def test_verification_cli():
    script = ROOT / "skills/due-guardrail-ja/scripts/resolve_date.py"
    for expr, result in [
        ("来週金曜", "NG (expected 2026-05-29)"),
        ("再来週金曜", "OK"),
        ("3営業日以内", "UNVERIFIABLE"),
    ]:
        out = subprocess.check_output(
            [sys.executable, str(script), "--verify", "2026-05-20", expr, "2026-06-05"], text=True
        )
        assert out.strip() == result
