"""Compatibility entry point for older Compose configurations."""
import runpy
import sys

sys.path.insert(0, "/app/src")
runpy.run_path("/app/src/main.py", run_name="__main__")
