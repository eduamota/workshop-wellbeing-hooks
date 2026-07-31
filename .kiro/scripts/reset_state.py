#!/usr/bin/env python3
"""
Reset Wellbeing State
======================
Utility to reset all state files — useful during workshop demos
or when you want to start fresh.

Usage:
    python3 .kiro/scripts/reset_state.py           # Reset all
    python3 .kiro/scripts/reset_state.py break     # Reset only break timer
    python3 .kiro/scripts/reset_state.py frustration  # Reset only frustration state
    python3 .kiro/scripts/reset_state.py activity  # Reset only activity tracker
    python3 .kiro/scripts/reset_state.py demo      # Set break timer to 44 min ago (triggers on next Stop)
"""

import sys
import time
import json
from pathlib import Path

STATE_FILES = {
    "break": Path("/tmp/kiro_wellbeing_state.json"),
    "frustration": Path("/tmp/kiro_frustration_state.json"),
    "activity": Path("/tmp/kiro_activity_state.json"),
}


def reset_break():
    """Reset break timer to now."""
    state = {"last_break": time.time(), "nudge_count": 0, "exercises_used": []}
    with open(STATE_FILES["break"], "w") as f:
        json.dump(state, f)
    print("Break timer reset to now.")


def reset_frustration():
    """Reset frustration counter."""
    state = {
        "daily_count": 0,
        "date": time.strftime("%Y-%m-%d"),
        "last_nudge": 0,
        "session_frustrations": []
    }
    with open(STATE_FILES["frustration"], "w") as f:
        json.dump(state, f)
    print("Frustration state reset.")


def reset_activity():
    """Reset activity tracker."""
    state = {
        "tool_calls": [],
        "saves": [],
        "last_nudge": 0,
        "chain_since_prompt": 0
    }
    with open(STATE_FILES["activity"], "w") as f:
        json.dump(state, f)
    print("Activity tracker reset.")


def demo_mode():
    """Set break timer to 44 minutes ago — next Stop trigger will fire the nudge."""
    state = {
        "last_break": time.time() - (46 * 60),  # 46 min ago (over 45-min threshold)
        "nudge_count": 0,
        "exercises_used": []
    }
    with open(STATE_FILES["break"], "w") as f:
        json.dump(state, f)
    print("Demo mode: break timer set to 46 min ago (over the 45-min threshold).")
    print("The next 'Stop' trigger (after agent completes a turn) will fire the break nudge.")


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "all"

    if target == "all":
        reset_break()
        reset_frustration()
        reset_activity()
        print("\nAll wellbeing state reset.")
    elif target == "break":
        reset_break()
    elif target == "frustration":
        reset_frustration()
    elif target == "activity":
        reset_activity()
    elif target == "demo":
        demo_mode()
    else:
        print(f"Unknown target: {target}")
        print("Options: all, break, frustration, activity, demo")
        sys.exit(1)


if __name__ == "__main__":
    main()
