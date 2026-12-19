"""Each app carries its own schedule.py so it can be copied alone. Keep them equal."""

from pathlib import Path

APPS = Path(__file__).parent.parent / "apps"


def test_every_schedule_copy_is_identical():
    copies = sorted(APPS.glob("*/schedule.py"))
    assert len(copies) >= 2
    assert len({copy.read_bytes() for copy in copies}) == 1, [str(c) for c in copies]


def test_t3_server_is_identical_to_t2():
    assert (APPS / "t3-enrollment/app.py").read_bytes() == (APPS / "t2-api/app.py").read_bytes()


def test_the_combined_app_is_made_of_the_same_modules():
    pairs = {"api.py": "t2-api/app.py", "alerts.py": "t5-alerts/alerts.py", "responder.py": "t7-help/responder.py"}
    for name, source in pairs.items():
        assert (APPS / "trash-pickup-all" / name).read_bytes() == (APPS / source).read_bytes(), name
