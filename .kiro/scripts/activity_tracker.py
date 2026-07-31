#!/usr/bin/env python3
"""
Activity Pattern Tracker for Kiro Hook
========================================
Monitors tool usage patterns to detect grinding behavior:
- Rapid repeated saves (thrashing)
- Long unbroken chains of tool calls (tunnel vision)
- Repetitive error patterns (banging head against wall)

Fires on PostToolUse — tracks every tool invocation and flags unhealthy patterns.

This is a lightweight state tracker — it only outputs a nudge when a concerning
pattern is detected. Most invocations are silent.

Customize:
- RAPID_THRESHOLD: saves in N minutes that signal thrashing
- CHAIN_THRESHOLD: consecutive tool calls without a break
- REPETITION_THRESHOLD: same error pattern repeated N times
"""

import os
import sys
import time
import json
from pathlib import Path
from collections import Counter

STATE_FILE = Path("/tmp/kiro_activity_state.json")

# Thresholds
RAPID_SAVE_THRESHOLD = 15  # saves in 5 minutes = thrashing
RAPID_WINDOW_SEC = 300  # 5-minute window
CHAIN_THRESHOLD = 30  # tool calls without human prompt = tunnel vision
COOLDOWN_SEC = 1800  # 30 minutes between nudges


def load_state():
    """Load activity tracking state."""
    if STATE_FILE.exists():
        try:
            with open(STATE_FILE) as f:
                return json.load(f)
        except (json.JSONDecodeError, KeyError):
            pass
    return {
        "tool_calls": [],  # list of timestamps
        "saves": [],  # list of timestamps for save operations
        "last_nudge": 0,
        "chain_since_prompt": 0
    }


def save_state(state):
    """Persist state."""
    with open(STATE_FILE, "w") as f:
        json.dump(state, f)


def check_rapid_saves(state):
    """Detect thrashing — too many saves in a short window."""
    now = time.time()
    recent_saves = [t for t in state["saves"] if now - t < RAPID_WINDOW_SEC]
    state["saves"] = recent_saves  # Prune old entries

    if len(recent_saves) >= RAPID_SAVE_THRESHOLD:
        return (
            f"I notice {len(recent_saves)} file operations in the last 5 minutes. "
            "That pattern often means you're trying small tweaks hoping something sticks.\n\n"
            "Pause for 60 seconds and ask yourself: Am I changing things systematically, "
            "or am I thrashing?\n\n"
            "If thrashing — tell me what you're trying to achieve and I'll suggest "
            "a more structured approach. Sometimes the fastest path is to stop and think."
        )
    return None


def check_tunnel_vision(state):
    """Detect long chains without human interaction."""
    if state["chain_since_prompt"] >= CHAIN_THRESHOLD:
        state["chain_since_prompt"] = 0  # Reset
        return (
            f"That's {CHAIN_THRESHOLD}+ operations in a row. "
            "You might be in tunnel vision mode — executing without checking direction.\n\n"
            "Quick check: Is what you're doing still aligned with your original goal? "
            "Take 10 seconds to zoom out before continuing."
        )
    return None


def main():
    state = load_state()
    now = time.time()

    # Record this tool call
    state["tool_calls"].append(now)
    state["saves"].append(now)
    state["chain_since_prompt"] = state.get("chain_since_prompt", 0) + 1

    # Prune old tool calls (keep last hour)
    state["tool_calls"] = [t for t in state["tool_calls"] if now - t < 3600]

    # Check cooldown — don't nudge too often
    if now - state.get("last_nudge", 0) < COOLDOWN_SEC:
        save_state(state)
        sys.exit(0)

    # Check patterns
    nudge = check_rapid_saves(state) or check_tunnel_vision(state)

    if nudge:
        state["last_nudge"] = now
        save_state(state)
        print(nudge)
    else:
        save_state(state)

    sys.exit(0)


if __name__ == "__main__":
    main()
