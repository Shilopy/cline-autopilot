#!/usr/bin/env sh
# ============================================================
#  Cline AutoPilot — installer for macOS / Linux
#  Copies the portable template into the CURRENT project and
#  starts the full AutoPilot cycle (8 steps, no questions).
#
#  Usage:  ./install.sh
# ============================================================
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
TEMPLATE_DIR="$SCRIPT_DIR/template"

echo
echo " === Cline AutoPilot ==="
echo " Copying template files into current directory..."
echo

cp -R "$TEMPLATE_DIR/." .

echo " Template copied."
echo
echo " Starting AutoPilot (8 steps, auto mode)..."
echo

python _autopilot/start.py --auto

echo
echo " Done. Cline is now following the rules."
echo " See RULES_INDEX.md and NAPOMINALKA.md in your project root."
