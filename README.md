# ascii-gallery

Famous paintings, reborn as colored ASCII art in your terminal — each one
pulses (shrink/grow breathing) and then slowly swirls into focus until the
full picture appears.

## Structure

```
ascii-gallery/
  common/
    ascii_engine.py   # image -> ASCII grid + breathing/reveal animation
    fetch_image.py     # helper to download a painting for a new project
  project1_starry_night/
    assets/starry_night.jpg
    starry_night.py
  project2_.../         # next painting, same pattern
```

Each `projectN_*` folder is self-contained: an `assets/` image and a short
script that calls into `common/ascii_engine.py`.

## Run

```bash
pip install -r requirements.txt
python3 project1_starry_night/starry_night.py
```

Make your terminal window reasonably large (and dark background +
truecolor support) before running — the ASCII grid sizes itself to fit.
Press Ctrl+C to stop early.

## Adding a new painting

1. Find a public-domain image (Wikimedia Commons works well — grab a
   `.../thumb/.../1280px-...jpg` URL so the file stays small).
2. `mkdir -p projectN_name/assets`
3. `python3 common/fetch_image.py <url> projectN_name/assets/name.jpg`
4. Copy `project1_starry_night/starry_night.py`, point `IMAGE` at the new
   file, and update the title.
