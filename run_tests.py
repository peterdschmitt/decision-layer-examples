"""Run every example's offline routing checks. No key or network needed."""

import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "examples")
failed = 0
for name in sorted(os.listdir(ROOT)):
    folder = os.path.join(ROOT, name)
    if not os.path.isdir(folder):
        continue
    tests = sorted(f[:-3] for f in os.listdir(folder) if f.startswith("test_") and f.endswith(".py"))
    if tests:
        print(f"== {name}")
        failed |= subprocess.call([sys.executable, "-m", "unittest", "-q", *tests], cwd=folder)
sys.exit(failed)
