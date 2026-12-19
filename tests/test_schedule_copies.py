"""Each app carries its own schedule.py so it can be copied alone. Keep them equal."""

from pathlib import Path

APPS = Path(__file__).parent.parent / "apps"


def test_every_schedule_copy_is_identical():
    copies = sorted(APPS.glob("*/schedule.py"))
    assert len(copies) >= 2
    assert len({copy.read_bytes() for copy in copies}) == 1, [str(c) for c in copies]
