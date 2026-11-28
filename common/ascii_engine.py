"""
Shared engine: turns an image into a colored ASCII grid and animates it
in the terminal with a slow zoom-out intro (close-up on the center pulling
back to the full picture) followed by a slow swirl-style reveal.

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

import numpy as np
from PIL import Image

# Darkest -> brightest characters. Order matters: index scales with luminance.
# A long, dense ramp (classic ASCII-art charset) gives a busy, textured look
# of hand-picked symbols rather than a smooth gradient of a few blocks.
RAMP = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
_RAMP_ARR = np.array(list(RAMP))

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


def _frame_from_image(img: Image.Image, cols: int, rows: int, jitter: float = 0.0,
                       sat: float = 1.9) -> AsciiFrame:
    """Resample a PIL image (any crop/size) into a cols x rows AsciiFrame.

    Always resizes straight from the (possibly cropped) source with
    anti-aliasing, so zooming in/out stays smooth instead of blockily
    magnifying an already-discretized low-res grid.
    """
    # Terminal character cells are roughly twice as tall as wide, so we
    # stretch the vertical sampling to keep proportions looking right.
    resized = img.resize((cols, rows * 2), Image.LANCZOS)
    arr = np.asarray(resized).astype(np.float32)
    avg = (arr[0::2] + arr[1::2]) / 2.0  # average the two source rows per cell
    r, g, b = avg[..., 0], avg[..., 1], avg[..., 2]

    # Boost saturation so colors read as vivid instead of washed-out.
    mean = (r + g + b) / 3.0
    nr = np.clip(mean + (r - mean) * sat, 0, 255)
    ng = np.clip(mean + (g - mean) * sat, 0, 255)
    nb = np.clip(mean + (b - mean) * sat, 0, 255)

    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    ramp_last = len(RAMP) - 1
    idx = lum * ramp_last
    if jitter:
        idx = idx + np.random.uniform(-jitter, jitter, size=idx.shape)
    idx = np.clip(np.rint(idx), 0, ramp_last).astype(int)

    chars = _RAMP_ARR[idx]
    colors = np.stack([nr, ng, nb], axis=-1).astype(int)
    return AsciiFrame(cols=cols, rows=rows, chars=chars.tolist(), colors=colors.tolist())


def load_image(path: str) -> Image.Image:
    return Image.open(path).convert("RGB")


def image_to_ascii(path: str, cols: int, rows: int) -> AsciiFrame:
    """Resample `path` to a cols x rows grid of (char, color) cells."""
    return _frame_from_image(load_image(path), cols, rows, jitter=1.2)


def ensure_own_window() -> None:
    """If we're running inside whatever terminal launched us (e.g. an IDE's
    integrated terminal), relaunch this same script in a fresh Terminal.app
    window on macOS and exit the original process. No-op on other platforms
    or if we're already the relaunched instance."""
    if sys.platform != "darwin" or os.environ.get("ASCII_ENGINE_OWN_WINDOW"):
        return
    import shlex
    import subprocess

    script = os.path.abspath(sys.argv[0])
    cwd = os.getcwd()
    shell_cmd = (
        f"cd {shlex.quote(cwd)} && "
        f"ASCII_ENGINE_OWN_WINDOW=1 {shlex.quote(sys.executable)} {shlex.quote(script)}"
    )
    # Escape for embedding inside an AppleScript double-quoted string literal.
    escaped = shell_cmd.replace("\\", "\\\\").replace('"', '\\"')
    applescript = (
        f'tell application "Finder" to set screenBounds to bounds of window of desktop\n'
        f'tell application "Terminal"\n'
        f'    activate\n'
        f'    do script "{escaped}"\n'
        f'    set bounds of front window to screenBounds\n'
        f'end tell'
    )
    subprocess.Popen(["osascript", "-e", applescript])
    sys.exit(0)


def term_size(max_cols: int = 220, max_rows: int = 90):
    size = shutil.get_terminal_size(fallback=(100, 40))
    cols = min(max_cols, size.columns - 2)
    rows = min(max_rows, size.lines - 3)
    return max(20, cols), max(10, rows)


def _render(frame: AsciiFrame, mask=None, out=sys.stdout):
    """Draw one frame. `mask[y][x]` (if given) must be truthy for a cell to
    show; otherwise a blank space is drawn."""
    out.write(HOME)
    lines = []
    cols, rows = frame.cols, frame.rows
    for y in range(rows):
        row_chars = []
        for x in range(cols):
            if mask is not None and not mask[y][x]:
                row_chars.append(" ")
                continue
            ch = frame.chars[y][x]
            r, g, b = frame.colors[y][x]
            row_chars.append(f"{_truecolor(r, g, b)}{ch}")
        lines.append("".join(row_chars) + "\x1b[0m")
    out.write("\n".join(lines))
    out.flush()


def _ease_out_cubic(t: float) -> float:
    return 1 - (1 - t) ** 3


def zoom_out(img: Image.Image, cols: int, rows: int, duration: float = 5.5, fps: int = 24,
             start_frac: float = 0.16, out=sys.stdout):
    """Slowly pull back from a close-up on the center of the image to the
    full picture, once, with no back-and-forth pulsing. Each frame is
    resampled fresh from the source image so the zoom stays smooth and the
    glyphs don't flicker/jump around."""
    w, h = img.size
    cx, cy = w / 2.0, h / 2.0
    total_frames = max(1, int(duration * fps))
    delay = 1 / fps
    for i in range(total_frames + 1):
        t = _ease_out_cubic(i / total_frames)
        frac = start_frac + (1 - start_frac) * t
        half_w, half_h = w * frac / 2.0, h * frac / 2.0
        box = (cx - half_w, cy - half_h, cx + half_w, cy + half_h)
        cropped = img.crop(box)
        frame = _frame_from_image(cropped, cols, rows, jitter=0.0)
        _render(frame, mask=None, out=out)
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
        _render(frame, mask=mask, out=out)
        time.sleep(delay)
    _render(frame, mask=None, out=out)  # final clean full frame


def play(image_path: str, title: str, hold_seconds: float = 4.0, out=sys.stdout):
    """Full sequence: load image -> slow zoom-out -> hold on the full picture."""
    cols, rows = term_size()
    img = load_image(image_path)

    out.write(HIDE_CURSOR + CLEAR_SCREEN)
    try:
        zoom_out(img, cols, rows, out=out)
        time.sleep(hold_seconds)
    except KeyboardInterrupt:
        pass
    finally:
        out.write("\x1b[0m\n" + SHOW_CURSOR)
        out.flush()
