# CLI Alarm Clock

A small command-line alarm clock in Python. Set a time, watch a live countdown,
get alerted when it hits.

## Usage

```bash
python alarm.py 14:30       # set an alarm for 2:30 PM (24-hour format)
python alarm.py 07:05:00    # HH:MM:SS also accepted
python alarm.py             # no arg -> prompts interactively
```

Press `Ctrl+C` at any time while waiting to cancel. When the alarm fires, press
Enter to dismiss it.

## Running tests

```bash
pip install pytest
python -m pytest test_alarm.py -v
```

## Design decisions & assumptions

The brief was intentionally open, so these are the calls I made and why:

- **24-hour, absolute time input only.** Avoids AM/PM ambiguity and keeps
  parsing (and the tests) simple. Relative input ("in 10 minutes") would be a
  natural next feature but wasn't core to demonstrating the CLI/UX decisions.
- **A time already passed today rolls to tomorrow, rather than erroring.**
  This matches how a real alarm clock behaves — you don't get punished for
  setting a 7:00 AM alarm at 8:00 PM. It's an assumption worth flagging rather
  than a fact, so the tool prints an explicit message when it does this
  (`"scheduling for tomorrow at ..."`) instead of silently doing something
  the user didn't ask for.
- **A live countdown while waiting**, updated in place on one line, so the
  tool never looks hung. Silence during a long wait is a common trust
  problem in CLI tools.
- **Ringing requires an explicit dismissal (Enter key)**, not just a timeout
  or single beep, so the alarm can't be missed by someone stepping away.
- **Core time logic is separated from I/O and `sleep()`.** `parse_time`,
  `next_alarm_datetime`, and `format_remaining` are pure functions that take
  `now` as a parameter rather than calling `datetime.now()` internally. That
  makes them testable without mocking the clock or waiting in real time,
  which is why the test suite runs in ~0.02s despite testing rollover
  behavior across midnight.

## Scope

**In scope:** single alarm, absolute time input, input validation with
actionable error messages, live countdown, clear ring/dismiss state, clean
cancel via Ctrl+C.

**Explicitly out of scope** (would be natural next steps, not attempted here
to stay inside the time box): multiple concurrent alarms, snooze, persisted
alarms across restarts, custom sound files, timezone handling, recurring
alarms.

## Process notes (how AI was used)

I used Claude to think through the problem before writing code, in three
passes:

1. **Requirements refinement** — since the brief had no spec, I asked Claude
   to help scope a 30-minute alarm clock exercise, then had it draft the
   actual requirements once I clarified this is a hiring exercise weighted
   toward CLI design/UX rather than feature count. This is what shaped the
   "in scope / out of scope" list above and the emphasis on error messages,
   the past-time rollover, and the countdown display.
2. **Design** — I asked for a structure that keeps timing logic pure and
   testable, separate from the CLI and the blocking wait loop, so behavior
   like midnight rollover could be unit tested directly.
3. **Implementation** — Claude generated the initial `alarm.py` and
   `test_alarm.py` from that design; I ran the test suite myself
   (`pytest -v`, 11/11 passing) to verify it before treating it as done,
   and reviewed the code for the assumptions above rather than taking the
   output at face value.
