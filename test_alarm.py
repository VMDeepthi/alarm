from datetime import datetime, timedelta, time as dt_time
import pytest
from alarm import parse_time, next_alarm_datetime, format_remaining


# --- parse_time ---

def test_parse_time_hh_mm():
    assert parse_time("14:30") == dt_time(14, 30)


def test_parse_time_hh_mm_ss():
    assert parse_time("07:05:09") == dt_time(7, 5, 9)


def test_parse_time_invalid_values_raise():
    with pytest.raises(ValueError):
        parse_time("25:99")


def test_parse_time_garbage_raises():
    with pytest.raises(ValueError):
        parse_time("not a time")


def test_parse_time_strips_whitespace():
    assert parse_time("  09:15  ") == dt_time(9, 15)


# --- next_alarm_datetime ---

def test_next_alarm_datetime_future_today():
    now = datetime(2026, 7, 27, 10, 0, 0)
    target = dt_time(14, 30)
    assert next_alarm_datetime(target, now=now) == datetime(2026, 7, 27, 14, 30, 0)


def test_next_alarm_datetime_past_today_rolls_to_tomorrow():
    now = datetime(2026, 7, 27, 15, 0, 0)
    target = dt_time(9, 0)
    assert next_alarm_datetime(target, now=now) == datetime(2026, 7, 28, 9, 0, 0)


def test_next_alarm_datetime_exact_now_rolls_to_tomorrow():
    # Being equal to "now" counts as already passed, not "ring immediately."
    now = datetime(2026, 7, 27, 9, 0, 0)
    target = dt_time(9, 0)
    assert next_alarm_datetime(target, now=now) == datetime(2026, 7, 28, 9, 0, 0)


# --- format_remaining ---

def test_format_remaining_basic():
    assert format_remaining(timedelta(hours=1, minutes=2, seconds=3)) == "1:02:03"


def test_format_remaining_negative_clamped_to_zero():
    assert format_remaining(timedelta(seconds=-5)) == "0:00:00"


def test_format_remaining_zero():
    assert format_remaining(timedelta(seconds=0)) == "0:00:00"
