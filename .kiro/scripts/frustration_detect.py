#!/usr/bin/env python3
"""
Frustration Detection Script for Kiro Hook
============================================
Analyzes user prompt language for frustration signals and provides
supportive context to the agent before it responds.

How it works:
- Reads the user's prompt from USER_PROMPT environment variable
- Checks for frustration indicators (language patterns + intensity)
- If detected, outputs a supportive preamble that the agent sees
- Does NOT block the prompt (exit code 0) — just adds context
- Tracks frustration frequency to escalate suggestions over time

Key design decisions:
- Non-judgmental tone — never makes the user feel monitored
- Suggests, never forces — the user stays in control
- Escalates gently — first time is subtle, repeated signals suggest stepping away

Customize:
- Add/remove signals in FRUSTRATION_SIGNALS
- Adjust INTENSITY_THRESHOLD for sensitivity
- Modify response templates in get_response()
"""

import os
import sys
import time
import json
from pathlib import Path

STATE_FILE = Path("/tmp/kiro_frustration_state.json")

# Frustration signal categories with intensity weights
FRUSTRATION_SIGNALS = {
    # Direct frustration (weight 3 — clear signal)
    "high": [
        "this is broken", "nothing works", "i've tried everything",
        "what the hell", "this is stupid", "why won't this",
        "i give up", "this is impossible", "i hate this",
        "still not working", "same damn error", "for the love of",
        "are you kidding", "this makes no sense"
    ],
    # Moderate frustration (weight 2 — likely frustrated)
    "medium": [
        "still broken", "again?!", "ugh", "same error",
        "tried that already", "that didn't work either",
        "why is this so hard", "i don't understand why",
        "this should be simple", "what am i missing",
        "how is this still", "come on"
    ],
    # Mild signals (weight 1 — might just be thinking aloud)
    "low": [
        "hmm still", "not sure why", "confused about",
        "stuck on", "can't figure out", "having trouble with"
    ]
}

INTENSITY_THRESHOLD = 2  # Minimum score to trigger a response


def load_state():
    """Load frustration tracking state."""
    if STATE_FILE.exists():
        try:
            with open(STATE_FILE) as f:
                state = json.load(f)
                # Reset daily counter if it's a new day
                if state.get("date") != time.strftime("%Y-%m-%d"):
                    state["daily_count"] = 0
                    state["date"] = time.strftime("%Y-%m-%d")
                return state
        except (json.JSONDecodeError, KeyError):
            pass
    return {
        "daily_count": 0,
        "date": time.strftime("%Y-%m-%d"),
        "last_nudge": 0,
        "session_frustrations": []
    }


def save_state(state):
    """Persist state."""
    with open(STATE_FILE, "w") as f:
        json.dump(state, f)


def calculate_intensity(prompt):
    """Score the prompt for frustration intensity."""
    prompt_lower = prompt.lower()
    score = 0

    for signal in FRUSTRATION_SIGNALS["high"]:
        if signal in prompt_lower:
            score += 3

    for signal in FRUSTRATION_SIGNALS["medium"]:
        if signal in prompt_lower:
            score += 2

    for signal in FRUSTRATION_SIGNALS["low"]:
        if signal in prompt_lower:
            score += 1

    # Bonus signals: excessive punctuation, ALL CAPS words
    caps_words = sum(1 for word in prompt.split() if word.isupper() and len(word) > 2)
    score += caps_words

    exclamation_count = prompt.count("!")
    question_marks = prompt.count("?")
    if exclamation_count >= 3:
        score += 2
    if question_marks >= 3:
        score += 1

    return score


def get_response(intensity, daily_count, time_since_last):
    """Generate appropriate response based on intensity and history."""

    # Don't nudge too frequently — minimum 10 minutes between nudges
    if time_since_last < 600 and daily_count > 0:
        return None

    # First frustration of the day — gentle acknowledgment
    if daily_count == 0:
        if intensity >= 4:
            return (
                "I can tell this is frustrating. Before I respond — "
                "one slow breath. Sometimes 30 seconds of distance reveals "
                "what hours of staring won't.\n\n"
                "I'm going to try a completely fresh approach angle in my response."
            )
        else:
            return (
                "This seems tricky. Take a breath — I'll look at this "
                "from a fresh angle."
            )

    # Second+ frustration — escalate gently
    elif daily_count == 1:
        return (
            "Second time hitting a wall today. That's a signal worth listening to.\n\n"
            "Option A: I can try a fundamentally different approach.\n"
            "Option B: Take a 3-minute walk. Seriously — your subconscious "
            "processes problems better than conscious grinding.\n\n"
            "Either way, I'm here. What feels right?"
        )

    # Third+ — direct suggestion to step away
    else:
        return (
            f"This is frustration #{daily_count + 1} today. "
            "That's not a failure — it's your brain saying it needs a different mode.\n\n"
            "Honest suggestion: step away for 10 minutes. Get water, look out a window, "
            "move your body. When you come back, describe the problem from scratch "
            "as if explaining to a colleague. I'll approach it fresh too.\n\n"
            "The bug isn't going anywhere. Your energy is finite."
        )


def main():
    prompt = os.environ.get("USER_PROMPT", "")

    if not prompt:
        sys.exit(0)

    intensity = calculate_intensity(prompt)

    if intensity < INTENSITY_THRESHOLD:
        sys.exit(0)  # Not frustrated enough to trigger

    state = load_state()
    time_since_last = time.time() - state.get("last_nudge", 0)

    response = get_response(intensity, state["daily_count"], time_since_last)

    if response is None:
        sys.exit(0)  # Too soon since last nudge

    # Update state
    state["daily_count"] += 1
    state["last_nudge"] = time.time()
    state["session_frustrations"].append({
        "time": time.strftime("%H:%M"),
        "intensity": intensity
    })
    save_state(state)

    # Output goes into agent context (appended to user prompt)
    print(response)
    sys.exit(0)


if __name__ == "__main__":
    main()
