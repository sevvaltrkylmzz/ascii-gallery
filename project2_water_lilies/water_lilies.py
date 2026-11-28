"""Water Lilies, Setting Sun (Claude Monet) as a terminal ASCII animation.

Run:
    python3 water_lilies.py

Resize your terminal before running for a bigger picture — the ASCII
grid is sized to fit whatever terminal window you're using.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "common"))

from ascii_engine import ensure_own_window, play  # noqa: E402

IMAGE = os.path.join(os.path.dirname(__file__), "assets", "water_lilies.jpg")

if __name__ == "__main__":
    ensure_own_window()
    play(IMAGE, title="Water Lilies, Setting Sun - Claude Monet")
