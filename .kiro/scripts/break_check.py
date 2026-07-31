#!/usr/bin/env python3
"""
Break Reminder Script for Kiro Hook
====================================
Tracks continuous coding time and suggests micro-resets after a threshold.

How it works:
- Maintains a state file with the last break timestamp
- On each trigger (after agent turn completes), checks elapsed time
- If threshold exceeded, outputs a contextual micro-reset exercise
- Stdout is added to agent context, so the agent sees the suggestion

Customize:
- BREAK_THRESHOLD_MIN: minutes before nudging (default 45)
- STATE_FILE: where to store the timer state
- Add/modify exercises in the EXERCISES list
"""

import os
import sys
import time
import random
import json
from pathlib import Path

# Configuration - participants can customize these
BREAK_THRESHOLD_MIN = 45  # Minutes before suggesting a break
STATE_FILE = Path("/tmp/kiro_wellbeing_state.json")

# Variety of micro-reset exercises (randomized each time)
EXERCISES = [
    {
        "name": "Box Breathing",
        "duration": "3 minutes",
        "steps": [
            "Close your eyes or soften your gaze",
            "Breathe IN for 4 counts",
            "HOLD for 4 counts",
            "Breathe OUT for 4 counts",
            "HOLD for 4 counts",
            "Repeat 4-6 cycles",
            "Notice how your shoulders drop"
        ]
    },
    {
        "name": "Desk Stretch",
        "duration": "2 minutes",
        "steps": [
            "Stand up and push your chair back",
            "Interlace fingers, stretch arms overhead (10 sec)",
            "Drop hands, roll shoulders backward 5 times",
            "Tilt head left ear to left shoulder (10 sec each side)",
            "Shake out your hands for 5 seconds",
            "Sit back down with intention"
        ]
    },
    {
        "name": "5-4-3-2-1 Grounding",
        "duration": "2 minutes",
        "steps": [
            "Look away from your screen",
            "Name 5 things you can SEE",
            "Name 4 things you can TOUCH (touch them)",
            "Name 3 things you can HEAR",
            "Take 2 slow breaths",
            "Name 1 thing you're grateful for right now"
        ]
    },
    {
        "name": "Eye Rest + Refocus",
        "duration": "90 seconds",
        "steps": [
            "Close your eyes gently for 20 seconds",
            "Open and look at something 20+ feet away for 20 seconds",
            "Blink rapidly 10 times to refresh",
            "Take 3 deep breaths",
            "Before you resume: what's the ONE next thing to do?"
        ]
    },
    {
        "name": "Micro Walk",
        "duration": "3 minutes",
        "steps": [
            "Stand up — leave your phone at your desk",
            "Walk to the furthest point in your space (kitchen, window, hallway)",
            "While walking, notice the sensation of your feet on the ground",
            "At the far point, take 3 breaths looking at something natural (sky, plant, window)",
            "Walk back slowly",
            "Sit down and take one more breath before resuming"
        ]
    }
]


def load_state():
    """Load or initialize the session state."""
    if STATE_FILE.exists():
        try:
            with open(STATE_FILE) as f:
                return json.load(f)
        except (json.JSONDecodeError, KeyError):
            pass
    return {"last_break": time.time(), "nudge_count": 0, "exercises_used": []}


def save_state(state):
    """Persist state between hook invocations."""
    with open(STATE_FILE, "w") as f:
        json.dump(state, f)


def get_exercise(state):
    """Pick an exercise, avoiding repeats when possible."""
    available = [e for e in EXERCISES if e["name"] not in state.get("exercises_used", [])]
    if not available:
        # Reset rotation
        state["exercises_used"] = []
        available = EXERCISES
    exercise = random.choice(available)
    state["exercises_used"].append(exercise["name"])
    return exercise


def format_nudge(exercise, elapsed_min, nudge_count):
    """Format the nudge message that goes into agent context."""
    # Tone varies based on how many nudges today
    if nudge_count == 0:
        opener = f"Hey — you've been going strong for {int(elapsed_min)} minutes. Nice focus!"
    elif nudge_count == 1:
        opener = f"Another {int(elapsed_min)} minutes of solid work. Your brain could use a reset."
    else:
        opener = f"{int(elapsed_min)} minutes since your last break. Your best ideas often come after stepping away."

    steps_formatted = "\n".join(f"  {i+1}. {step}" for i, step in enumerate(exercise["steps"]))

    return f"""{opener}

Try this {exercise['duration']} reset — **{exercise['name']}**:
{steps_formatted}

Your code will be here when you get back. Timer reset."""


def main():
    state = load_state()
    elapsed_min = (time.time() - state["last_break"]) / 60

    if elapsed_min >= BREAK_THRESHOLD_MIN:
        exercise = get_exercise(state)
        state["nudge_count"] = state.get("nudge_count", 0) + 1
        state["last_break"] = time.time()  # Reset timer
        save_state(state)

        # Print to stdout — this gets added to agent context
        print(format_nudge(exercise, elapsed_min, state["nudge_count"] - 1))
    else:
        # No nudge needed — save state silently
        save_state(state)

    sys.exit(0)


if __name__ == "__main__":
    main()
