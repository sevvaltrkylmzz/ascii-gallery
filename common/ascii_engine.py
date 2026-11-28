"""
Shared engine: turns an image into a colored ASCII grid and animates it
in the terminal with a breathing (shrink/grow) intro followed by a slow
swirl-style reveal of the full picture.

Used by every project folder (project1_starry_night, project2_..., ...);
each project only supplies an image path + a couple of tuning knobs.
"""
from __future__ import annotations

import math
import os
import random
import shutil
import sys
import time
from dataclasses import dataclass

from PIL import Image

# Darkest -> brightest characters. Order matters: index scales with luminance.
RAMP = " .:-=+*#%@"

# ANSI helpers
HIDE_CURSOR = "\x1b[?25l"
SHOW_CURSOR = "\x1b[?25h"
CLEAR_SCREEN = "\x1b[2J"
HOME = "\x1b[H"


def _truecolor(r: int, g: int, b: int) -> str:
    return f"\x1b[38;2;{r};{g};{b}m"


@dataclass
class AsciiFrame:
    cols: int
    rows: int
    chars: list       # rows of chars
    colors: list      # rows of (r,g,b)


def image_to_ascii(path: str, cols: int, rows: int) -> AsciiFrame:
    """Resample `path` to a cols x rows grid of (char, color) cells."""
    img = Image.open(path).convert("RGB")
    # Terminal character cells are roughly twice as tall as wide, so we
    # stretch the vertical sampling to keep proportions looking right.
    img = img.resize((cols, rows * 2), Image.LANCZOS)

    chars: list = []
    colors: list = []
    ramp_last = len(RAMP) - 1
    for y in range(rows):
        char_row = []
        color_row = []
        for x in range(cols):
            # average the two source rows this terminal row represents
            r1, g1, b1 = img.getpixel((x, y * 2))
            r2, g2, b2 = img.getpixel((x, y * 2 + 1))
            r, g, b = (r1 + r2) // 2, (g1 + g2) // 2, (b1 + b2) // 2
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            char_row.append(RAMP[min(ramp_last, int(lum * ramp_last))])
            color_row.append((r, g, b))
        chars.append(char_row)
        colors.append(color_row)
    return AsciiFrame(cols=cols, rows=rows, chars=chars, colors=colors)


def term_size(max_cols: int = 120, max_rows: int = 46):
    size = shutil.get_terminal_size(fallback=(100, 40))
    cols = min(max_cols, size.columns - 2)
    rows = min(max_rows, size.lines - 3)
    return max(20, cols), max(10, rows)


def _render(frame: AsciiFrame, mask=None, scale: float = 1.0, out=sys.stdout):
    """Draw one frame. `mask[y][x]` (if given) must be truthy for a cell to
    show; otherwise a blank space is drawn. `scale` shrinks the picture
    toward the center, padding the rest with blank space (the breathing
    effect)."""
    out.write(HOME)
    lines = []
    cols, rows = frame.cols, frame.rows
    pad_x = int(cols * (1 - scale) / 2)
    pad_y = int(rows * (1 - scale) / 2)
    inner_w = max(1, cols - 2 * pad_x)
    inner_h = max(1, rows - 2 * pad_y)

    for y in range(rows):
        row_chars = []
        src_y = pad_y <= y < pad_y + inner_h
        for x in range(cols):
            src_x = pad_x <= x < pad_x + inner_w
            if not (src_x and src_y):
                row_chars.append(" ")
                continue
            # map screen cell back to the source grid when scaled
            sx = min(cols - 1, int((x - pad_x) * cols / inner_w))
            sy = min(rows - 1, int((y - pad_y) * rows / inner_h))
            if mask is not None and not mask[sy][sx]:
                row_chars.append(" ")
                continue
            ch = frame.chars[sy][sx]
            r, g, b = frame.colors[sy][sx]
            row_chars.append(f"{_truecolor(r, g, b)}{ch}")
        lines.append("".join(row_chars) + "\x1b[0m")
    out.write("\n".join(lines))
    out.flush()


def breathe(frame: AsciiFrame, cycles: int = 2, steps: int = 14, fps: int = 30, out=sys.stdout):
    """Shrink-then-grow pulse, a few times, before the reveal."""
    delay = 1 / fps
    for _ in range(cycles):
        for i in list(range(steps)) + list(range(steps, -1, -1)):
            scale = 0.35 + 0.65 * (i / steps)
            _render(frame, mask=None, scale=scale, out=out)
            time.sleep(delay)


def _swirl_order(cols: int, rows: int, swirl_strength: float = 2.2):
    """Return cell coordinates ordered along a spiral radiating from the
    center, with a gentle angular swirl — echoes the brushstroke motion of
    Starry Night and reads nicely as a generic 'painting coming together'
    reveal for any image."""
    cx, cy = cols / 2.0, rows / 2.0
    max_r = math.hypot(cx, cy)
    cells = []
    for y in range(rows):
        for x in range(cols):
            dx, dy = (x + 0.5 - cx), (y + 0.5 - cy) * 2  # un-squash aspect
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx) + swirl_strength * (r / max_r)
            cells.append((r - 0.15 * math.sin(theta * 2), x, y))
    cells.sort(key=lambda c: c[0])
    return [(x, y) for _, x, y in cells]


def reveal(frame: AsciiFrame, duration: float = 4.0, fps: int = 30, out=sys.stdout):
    """Slowly unveil the full picture, swirling outward from the center."""
    order = _swirl_order(frame.cols, frame.rows)
    mask = [[False] * frame.cols for _ in range(frame.rows)]
    total_frames = max(1, int(duration * fps))
    per_frame = max(1, len(order) // total_frames)
    delay = 1 / fps

    idx = 0
    while idx < len(order):
        for _ in range(per_frame):
            if idx >= len(order):
                break
            x, y = order[idx]
            mask[y][x] = True
            idx += 1
        _render(frame, mask=mask, scale=1.0, out=out)
        time.sleep(delay)
    _render(frame, mask=None, scale=1.0, out=out)  # final clean full frame


def play(image_path: str, title: str, hold_seconds: float = 3.0, out=sys.stdout):
    """Full sequence: load image -> breathing pulse -> swirl reveal -> hold."""
    cols, rows = term_size()
    frame = image_to_ascii(image_path, cols, rows)

    out.write(HIDE_CURSOR + CLEAR_SCREEN)
    try:
        breathe(frame, out=out)
        reveal(frame, out=out)
        time.sleep(hold_seconds)
    except KeyboardInterrupt:
        pass
    finally:
        out.write("\x1b[0m\n" + SHOW_CURSOR)
        out.flush()
