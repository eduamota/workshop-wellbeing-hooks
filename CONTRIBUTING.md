# Contributing

Thanks for building on these wellbeing hooks! Whether you customized something during the workshop or had an idea after, contributions are welcome.

## Quick Contributions

### Add a new exercise to the break reminder

1. Fork the repo
2. Add your exercise to the `EXERCISES` list in `.kiro/scripts/break_check.py`:

```python
{
    "name": "Your Exercise Name",
    "duration": "2-3 minutes",
    "steps": [
        "Step 1 — clear, actionable instruction",
        "Step 2 — include timing where helpful (e.g., '10 seconds')",
        "Step 3 — keep it doable at a desk",
        "Step 4 — end with a transition back to work"
    ]
}
```

3. Open a PR with the title: `exercise: <name>`

**Good exercises are:**
- Doable at a desk or standing beside it
- 2-3 minutes max
- No equipment needed
- Inclusive (no assumptions about physical ability)
- End with a clear "return to work" moment

### Add frustration signals

Add phrases to `.kiro/scripts/frustration_detect.py` under the appropriate weight:

```python
"high": [...]    # Weight 3 — clearly frustrated
"medium": [...]  # Weight 2 — likely frustrated
"low": [...]     # Weight 1 — might just be thinking aloud
```

**Guidelines:**
- Use lowercase (matching is case-insensitive)
- Avoid phrases that are commonly used in non-frustrated contexts
- Test with: `USER_PROMPT="your phrase here" python3 .kiro/scripts/frustration_detect.py`

### Add a new hook

Create a new file in `.kiro/hooks/` following the format:

```json
{
  "version": "v1",
  "hooks": [
    {
      "name": "your-hook-name",
      "description": "What it does and why it helps",
      "trigger": "TriggerType",
      "action": {
        "type": "command",
        "command": "python3 .kiro/scripts/your_script.py"
      },
      "timeout": 10,
      "enabled": true
    }
  ]
}
```

If your hook needs a script, add it to `.kiro/scripts/` with:
- A module docstring explaining what it does
- Only stdlib imports (no pip packages)
- Graceful handling of missing state files
- Silent exit (no output) when no action is needed

## Stretch Goal Ideas

These are open for anyone to tackle. Check [Issues](https://github.com/eduamota/workshop-wellbeing-hooks/issues) for current status.

| Idea | Difficulty | Description |
|------|-----------|-------------|
| Calendar-aware nudges | Medium | Check macOS calendar for meetings in next 10 min, auto-suggest grounding |
| Git-aware break reset | Easy | Reset the break timer on `git commit` (natural stopping point) |
| Sound cues | Easy | Play a gentle chime (`afplay` on macOS) alongside the text nudge |
| Adaptive thresholds | Medium | If user consistently codes past 45 min, gradually adjust to 50, 55... |
| Mood logging | Medium | Ask for a 1-5 energy score at each break; write to a CSV for weekly review |
| Team dashboard | Hard | Anonymized pattern sharing (nudge frequency, break compliance) via a shared endpoint |
| Multi-language signals | Easy | Add frustration phrases in Spanish, Portuguese, etc. |
| VS Code / Cursor port | Medium | Adapt the hook JSON format for non-Kiro editors using their extension APIs |

## Pull Request Guidelines

1. **One feature per PR** — makes review fast
2. **Test your changes** — run the relevant script manually and confirm expected behavior
3. **Update the README** if your change adds user-visible features
4. **No external dependencies** — everything must run with Python stdlib only
5. **Privacy-first** — no network calls, no logging of prompt content, no persistent personal data

## Code Style

- Python scripts: clear variable names, docstrings on modules and non-obvious functions
- Hook JSON: include a `description` field explaining what the hook does
- Keep scripts under 200 lines — split into a new script if it grows beyond that
- Comments for "why", not "what" — the code should be readable without comments explaining obvious operations

## Testing Your Changes

```bash
# Reset state for a clean test
python3 .kiro/scripts/reset_state.py all

# Test break reminder
python3 .kiro/scripts/reset_state.py demo
python3 .kiro/scripts/break_check.py

# Test frustration detection
USER_PROMPT="your test phrase here" python3 .kiro/scripts/frustration_detect.py

# Test activity tracker (run multiple times rapidly to trigger)
for i in {1..20}; do python3 .kiro/scripts/activity_tracker.py; done
```

## Questions?

Open an issue or reach out during the workshop. No contribution is too small — even a single new exercise or frustration phrase helps everyone.
