"""Tiny helper for adding a new painting to the gallery.

Usage:
    python3 common/fetch_image.py <image_url> <project_folder>/assets/<name>.jpg

Example (Wikimedia Commons thumbnail URL keeps file sizes sane):
    python3 common/fetch_image.py \\
        "https://upload.wikimedia.org/wikipedia/commons/thumb/.../1280px-x.jpg" \\
        project2_the_scream/assets/the_scream.jpg
"""
import sys
import urllib.request


def fetch(url: str, out_path: str) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "ascii-gallery/1.0"})
    with urllib.request.urlopen(req) as resp, open(out_path, "wb") as f:
        f.write(resp.read())
    print(f"saved {out_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    fetch(sys.argv[1], sys.argv[2])
