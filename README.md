# Developer Wellbeing Hooks for Kiro

A set of Kiro agent hooks that embed wellbeing practices into your coding workflow. Built for a hands-on workshop, but designed to keep running after.

## The Idea

Your IDE already watches your code for bugs. Why not watch your *patterns* for burnout?

These hooks use Kiro's trigger system to:
- **Nudge breaks** after sustained deep work (not arbitrary timers — pattern-aware)
- **Detect frustration** in your prompt language and suggest resets before you spiral
- **Track grinding patterns** (rapid saves, tunnel vision) and intervene early
- **Bookend your day** with intention-setting and reflection

None of these block your work. They add supportive context that the agent sees and responds to naturally.

## Quick Setup

```bash
# Copy hooks and scripts into your project
cp -r .kiro/hooks/ <your-project>/.kiro/hooks/
cp -r .kiro/scripts/ <your-project>/.kiro/scripts/

# Make scripts executable
chmod +x <your-project>/.kiro/scripts/*.py

# That's it — hooks activate automatically in Kiro
```

## What's Included

### Hooks (`.kiro/hooks/`)

| Hook | Trigger | Type | What It Does |
|------|---------|------|-------------|
| `break-reminder` | `Stop` (after agent turn) | Shell Command | Tracks session time; nudges a micro-reset after 45 min |
| `frustration-detector` | `UserPromptSubmit` | Shell Command | Detects frustration language; adds supportive preamble |
| `activity-tracker` | `PostToolUse` | Shell Command | Monitors for thrashing/tunnel vision patterns |
| `morning-intention` | `SessionStart` | Agent Prompt | Asks you to set one daily focus intention |
| `end-of-day-reflection` | `Manual` | Agent Prompt | Summarizes day, captures tomorrow's priorities, shutdown ritual |
| `pre-meeting-grounding` | `Manual` | Agent Prompt | 2-min grounding exercise before meetings |

### Scripts (`.kiro/scripts/`)

| Script | Used By | Description |
|--------|---------|-------------|
| `break_check.py` | break-reminder hook | Time tracker with 5 rotating exercise types |
| `frustration_detect.py` | frustration-detector hook | NLP-lite frustration scoring with escalating responses |
| `activity_tracker.py` | activity-tracker hook | Pattern detection for rapid saves and tool chain length |
| `reset_state.py` | Workshop utility | Reset timers for demos or fresh starts |

## Customization Guide

### Adjust Break Timing

In `break_check.py`, change `BREAK_THRESHOLD_MIN`:
```python
BREAK_THRESHOLD_MIN = 45  # Default: 45 minutes
# Try 25 for Pomodoro-style, 60 for deep focus sessions
```

### Add Your Own Exercises

Add entries to the `EXERCISES` list in `break_check.py`:
```python
{
    "name": "Your Custom Reset",
    "duration": "2 minutes",
    "steps": [
        "Step 1...",
        "Step 2...",
        "Step 3..."
    ]
}
```

### Tune Frustration Sensitivity

In `frustration_detect.py`, adjust `INTENSITY_THRESHOLD`:
```python
INTENSITY_THRESHOLD = 2  # Default: 2 (sensitive)
# Set to 3-4 if you get too many false positives
# Set to 1 if you want very early detection
```

Add your own frustration signals:
```python
FRUSTRATION_SIGNALS = {
    "high": [
        "your phrases here",  # weight 3
    ],
    "medium": [
        "your phrases here",  # weight 2
    ],
    "low": [
        "your phrases here",  # weight 1
    ]
}
```

### Disable Individual Hooks

Set `"enabled": false` in any hook JSON, or delete the file:
```json
{
  "enabled": false  // Hook stays in place but won't fire
}
```

## Workshop Demo

To demo the break reminder firing:
```bash
python3 .kiro/scripts/reset_state.py demo
# Now the next agent turn completion will trigger a break nudge
```

To demo frustration detection, type a prompt like:
> "Why won't this work?! I've tried everything and it's still broken"

To reset all state:
```bash
python3 .kiro/scripts/reset_state.py all
```

## How It Works (Technical)

### Shell Command hooks
- Fire a Python script on each trigger
- Script checks state (timestamps, counters) stored in `/tmp/`
- If threshold met: prints to stdout (added to agent context)
- If not met: exits silently (no output = no impact)
- Exit code 0 = success; agent proceeds normally
- No credits consumed — runs locally

### Agent Prompt hooks
- Send a prompt directly to the agent
- Agent responds as if you typed it
- Consumes credits (one agent loop per trigger)
- Best for infrequent triggers (SessionStart, Manual)

### State Management
- All state in `/tmp/kiro_*.json` — survives restarts, cleared on reboot
- Each script manages its own state file independently
- No network calls, no external dependencies, no data leaves your machine

## Privacy & Safety

- **No data leaves your machine** — all processing is local Python
- **No health data stored** — tracks timestamps and counts only
- **No prompt content logged** — frustration detection checks patterns, doesn't store your text
- **All state is ephemeral** — lives in `/tmp/`, cleared on reboot
- **Non-blocking** — hooks never prevent you from working (exit code 0)
- **Easily disabled** — flip `enabled: false` or delete the hook file

## Requirements

- Kiro IDE (any version with hooks support)
- Python 3.8+ (already on most dev machines)
- No pip packages required — uses only stdlib (`os`, `sys`, `time`, `json`, `random`, `pathlib`)

## Workshop Extensions (Stretch Goals)

Ideas for participants who finish early:

1. **Calendar integration** — Check system calendar for meetings in next 10 min, auto-trigger grounding
2. **Git-aware breaks** — Reset break timer on `git commit` (commit = natural stopping point)
3. **Team patterns** — Share anonymized pattern data (nudge frequency) with a team dashboard
4. **Sound cues** — Play a gentle chime (`afplay` on macOS) alongside the text nudge
5. **Adaptive thresholds** — If you always dismiss at 45 min, gradually increase to 50, 55...
6. **Mood logging** — Track a 1-5 energy score at each break; visualize over a week
