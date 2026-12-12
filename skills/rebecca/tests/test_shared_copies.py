from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent.parent
SHARED = ["scripts/scoreboard.py", "references/scoreboard.md", "references/prototype-loop.md",
          "tests/test_scoreboard.py", "tests/test_shared_copies.py"]
OTHER = HERE.parent / ("rebecca" if HERE.name == "jennifer" else "jennifer")


@pytest.mark.parametrize("rel", SHARED)
def test_file_present(rel):
    assert (HERE / rel).is_file()


@pytest.mark.parametrize("rel", SHARED)
def test_identical_to_teammate(rel):
    if not OTHER.is_dir():
        pytest.skip("teammate skill not installed alongside")
    assert (HERE / rel).read_bytes() == (OTHER / rel).read_bytes(), f"{rel} differs between jennifer and rebecca; copy the edited one over"
