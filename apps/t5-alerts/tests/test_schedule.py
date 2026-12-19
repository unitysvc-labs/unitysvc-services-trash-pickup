from datetime import date

import pytest

from schedule import InvalidZip, pickup_days


@pytest.mark.parametrize("zip_code", ["", "1234", "123456", "abcde", "12345\n", "１２３４５", "12345&x=1"])
def test_rejects_anything_but_five_ascii_digits(zip_code):
    with pytest.raises(InvalidZip):
        pickup_days(zip_code, today=date(2026, 12, 19))


def test_same_zip_same_schedule():
    today = date(2026, 12, 19)
    assert pickup_days("78701", today=today) == pickup_days("78701", today=today)


def test_next_dates_fall_on_the_pickup_weekday_within_their_cycle():
    today = date(2026, 12, 19)
    for n in range(0, 100000, 997):
        days = pickup_days(f"{n:05d}", today=today)
        trash = date.fromisoformat(days["trash"]["next"])
        recycling = date.fromisoformat(days["recycling"]["next"])
        assert days["weekday"] in {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday"}
        assert trash.strftime("%A") == recycling.strftime("%A") == days["weekday"]
        assert 0 <= (trash - today).days < 7
        assert 0 <= (recycling - today).days < 14


def test_pickup_today_counts_and_recycling_alternates():
    first = pickup_days("78701", today=date(2026, 12, 19))
    day = date.fromisoformat(first["recycling"]["next"])
    assert pickup_days("78701", today=day)["recycling"]["next"] == day.isoformat()
    after = pickup_days("78701", today=date.fromordinal(day.toordinal() + 1))
    assert (date.fromisoformat(after["recycling"]["next"]) - day).days == 14


def test_says_it_is_demo_data():
    assert "demo" in pickup_days("78701", today=date(2026, 12, 19))["notice"].lower()
