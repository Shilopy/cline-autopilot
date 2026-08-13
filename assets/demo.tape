# VHS script for the README demo GIF
# Docs:      https://github.com/charmbracelet/vhs
#
# This is an "illustrative" recording: it types the output instead of
# running the real engine, so it works on any machine without a project.
# For a real run, see assets/README.md (terminalizer option).
#
# Generate:  vhs demo.tape   (from the assets directory)

Output demo.gif
Set Width 900
Set Height 520
Set FontSize 16
Set Padding 32
Set Margin 0
Set Theme "Dracula"
Set BorderRadius 12

# --- intro ---
Type "cd ~/my-project"
Enter
Sleep 500ms

Type "python _autopilot/start.py --auto"
Enter
Sleep 1200ms

# --- output ---
Type "  [1/8] Initialization"
Enter
Sleep 250ms
Type "        Stack detected: Python + Streamlit, PostgreSQL"
Enter
Sleep 500ms
Type "        .clinerules/ created"
Enter
Sleep 500ms
Type "  [2/8] Scanning project..."
Enter
Sleep 600ms
Type "  [3/8] Discovery - found 3 relevant rules from GitHub"
Enter
Sleep 600ms
Type "  [4/8] Onboarding - 2 safe rules installed"
Enter
Sleep 500ms
Type "  [5/8] RULES_INDEX.md generated"
Enter
Sleep 400ms
Type "  [6/8] Validation: OK"
Enter
Sleep 500ms
Type "  [7/8] Evaluation: 2 rules in use, 1 outdated"
Enter
Sleep 500ms
Type "  [8/8] NAPOMINALKA.md written"
Enter
Sleep 800ms
Type "  Done. Cline is now following the rules."
Enter
Sleep 1200ms
