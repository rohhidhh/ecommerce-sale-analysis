import re
from pathlib import Path

from olist import findings

README = Path(__file__).resolve().parents[1] / "README.md"


def readme_block() -> str:
    text = README.read_text(encoding="utf-8")
    start = text.index(findings.START)
    end = text.index(findings.END) + len(findings.END)
    return text[start:end]


def test_readme_findings_match_a_fresh_run(frames):
    assert readme_block() == findings.readme_block(frames)


def test_every_linked_image_exists():
    text = README.read_text(encoding="utf-8")
    links = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
    assert links, "README has no images"
    missing = [link for link in links if not (README.parent / link).exists()]
    assert missing == [], f"missing images: {missing}"
