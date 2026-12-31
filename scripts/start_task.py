#!/usr/bin/env python3
"""Create a task from a human-confirmed intake decision.

Alias wrapper around new_task.py; requires --decisions <INTAKE_DECISIONS.json>.
"""
import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    script = Path(__file__).resolve().parent / "new_task.py"
    raise SystemExit(subprocess.call([sys.executable, str(script)] + sys.argv[1:]))
