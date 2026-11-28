"""
Render the final ASCII-art frame of a project to a .png file, so the
README can show what the animation looks like without anyone having to
run it first.

Run:
    python3 common/render_preview.py project1_starry_night/assets/starry_night.jpg \
        project1_starry_night/assets/preview.png
"""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from ascii_engine import load_image, _frame_from_image  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

FONT_PATH = "/System/Library/Fonts/Menlo.ttc"
FONT_SIZE = 14
BG = (12, 12, 16)


def render_frame_to_png(frame, out_path: str):
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    cell_w = font.getbbox("M")[2] + 1
    cell_h = int(FONT_SIZE * 1.18)

    img = Image.new("RGB", (frame.cols * cell_w, frame.rows * cell_h), BG)
    draw = ImageDraw.Draw(img)

    for y in range(frame.rows):
        for x in range(frame.cols):
            ch = frame.chars[y][x]
            if ch == " ":
                continue
            r, g, b = frame.colors[y][x]
            draw.text((x * cell_w, y * cell_h), ch, font=font, fill=(r, g, b))

    img.save(out_path)
    print(f"saved {out_path} ({img.width}x{img.height})")


def main():
    image_path, out_path = sys.argv[1], sys.argv[2]
    cols, rows = 140, 60
    img = load_image(image_path)
    frame = _frame_from_image(img, cols, rows, jitter=1.2)
    render_frame_to_png(frame, out_path)


if __name__ == "__main__":
    main()
