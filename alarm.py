#!/usr/bin/env python3
"""A simple CLI alarm clock.

Usage:
    python alarm.py HH:MM[:SS]
    python alarm.py            # prompts interactively

See README.md for design decisions and scope notes.
"""
import argparse
import sys
import time as time_module
from datetime import datetime, timedelta, time as dt_time


def parse_time(time_str: str) -> dt_time:
    """Parse a HH:MM or HH:MM:SS 24-hour string into a time object.

    Raises ValueError with a message suitable for showing directly to the user.
    """
    time_str = time_str.strip()
    for fmt in ("%H:%M:%S", "%H:%M"):
        try:
            return datetime.strptime(time_str, fmt).time()
        except ValueError:
            continue
    raise ValueError(
        f"Could not parse '{time_str}'. Use 24-hour HH:MM or HH:MM:SS, e.g. 14:30 or 07:05:00."
    )


def next_alarm_datetime(target: dt_time, now: datetime = None) -> datetime:
    """Return the next datetime at which `target` occurs.

    If that time has already passed (or is exactly now) today, roll over to tomorrow.
    Pure function of `now` so it's testable without mocking the clock.
    """
    now = now or datetime.now()
    candidate = now.replace(
        hour=target.hour, minute=target.minute, second=target.second, microsecond=0
    )
    if candidate <= now:
        candidate += timedelta(days=1)
    return candidate


def format_remaining(delta: timedelta) -> str:
    """Format a timedelta as H:MM:SS for display. Negative deltas clamp to zero."""
    total_seconds = max(0, int(delta.total_seconds()))
    hours, rem = divmod(total_seconds, 3600)
    minutes, seconds = divmod(rem, 60)
    return f"{hours:d}:{minutes:02d}:{seconds:02d}"


def countdown_and_wait(target_dt: datetime, tick: float = 1.0) -> None:
    """Block until target_dt, printing a live countdown. Ctrl+C cancels cleanly."""
    try:
        while True:
            now = datetime.now()
            remaining = target_dt - now
            if remaining.total_seconds() <= 0:
                break
            sys.stdout.write(
                f"\rAlarm set for {target_dt.strftime('%H:%M:%S')} "
                f"— {format_remaining(remaining)} remaining...  "
            )
            sys.stdout.flush()
            time_module.sleep(tick)
    except KeyboardInterrupt:
        print("\nAlarm cancelled.")
        sys.exit(0)
    print()  # move to a new line before ringing


def ring() -> None:
    """Alert the user and wait for acknowledgment before exiting."""
    banner = "\n".join([
        "",
        "=" * 40,
        "        ALARM! WAKE UP!",
        "=" * 40,
    ])
    print(banner)
    for _ in range(3):
        sys.stdout.write("\a")
        sys.stdout.flush()
        time_module.sleep(0.5)
    input("Press Enter to dismiss the alarm... ")


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="A simple CLI alarm clock.")
    parser.add_argument(
        "time",
        nargs="?",
        default=None,
        help=(
            "Alarm time in 24-hour HH:MM or HH:MM:SS format (e.g. 14:30). "
            "If omitted, you'll be prompted."
        ),
    )
    return parser


def main() -> None:
    parser = build_arg_parser()
    args = parser.parse_args()

    time_str = args.time
    if time_str is None:
        time_str = input("Enter alarm time (HH:MM or HH:MM:SS, 24-hour): ")

    try:
        target_time = parse_time(time_str)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

    target_dt = next_alarm_datetime(target_time)
    if target_dt.date() != datetime.now().date():
        print(
            f"That time has already passed today — scheduling for tomorrow "
            f"at {target_dt.strftime('%H:%M:%S')}."
        )

    print(f"Alarm set for {target_dt.strftime('%Y-%m-%d %H:%M:%S')}. Press Ctrl+C to cancel.")
    countdown_and_wait(target_dt)
    ring()


if __name__ == "__main__":
    main()
