import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "doc_lint.py"


def lint(tmp_path, text):
    p = tmp_path / "doc.md"
    p.write_text(text, encoding="utf-8")
    return subprocess.run([sys.executable, str(SCRIPT), "all", str(p)], capture_output=True, text=True).stdout


def test_quoted_words_and_names_are_not_vague(tmp_path):
    out = lint(tmp_path, 'Users wrote "it is easy to lose data".\n쉽게읽기 앱은 무료다.\n')
    assert "easy" not in out and "쉽게" not in out


def test_plain_vague_word_still_flagged(tmp_path):
    assert "쉽게" in lint(tmp_path, "설정을 쉽게 만든다.\n")


def test_sample_label_counts_as_evidence_label(tmp_path):
    assert "$6" not in lint(tmp_path, "Price: $6/month [sample]\n")
