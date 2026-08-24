"""
Antigravity Token Monitor - Standalone GUI Launcher
.pyw extension launches Python without opening a black command prompt window.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from main import run_gui

if __name__ == "__main__":
    run_gui()
