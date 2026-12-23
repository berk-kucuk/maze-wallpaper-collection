# maze-wallpaper-collection

The **Maze Linux wallpapers**: stills, animated GIFs and `(live)` video loops,
installed as KPackage folders in `/usr/share/wallpapers/Maze*`. Pick one in
**Maze Wallpaper** (the `maze-wallpaper` app, which also plays the live ones) or
in Plasma's own wallpaper settings.

They used to ship inside `maze-branding`. They are separate so that a new
wallpaper does not make every machine rebuild its boot images.

## OLED stills

`Maze-Prism`, `Maze-Flow`, `Maze-Trace`, `Maze-Field`, `Maze-Signal` and
`Maze-Dawn` are procedural 2560×1440 stills on a true-black (0,0,0)
background. They need no Blender: the mark is rebuilt as vector geometry from
`design/wallpapers/blender/mark.json` and every effect is driven by its exact
signed distance field.

```sh
cd design/wallpapers/oled
python3 oled.py out --scale 0.5          # quick half-size previews
python3 oled.py out [name ...]           # final 2560x1440 renders
```

## Colour stills

Not every desktop is OLED-black. These are 2560×1440 stills in colour, most
of them light: `Maze-Papercut`, `Maze-Bauhaus`, `Maze-Riso`, `Maze-Forest`,
`Maze-Isomark` (`gen_v8.py`) and `Maze-Clay`, `Maze-Terrazzo`, `Maze-Facet`,
`Maze-Seigaiha`, `Maze-Lake`, `Maze-Strata` (`gen_v9.py`). The mark is drawn
from the rectangles of `design/maze-linux/maze-linux-mark.svg`, so it stays
sharp at any size.

```sh
cd design/wallpapers
python3 gen_v8.py <out> [name ...]   # papercut bauhaus riso forest isomark
python3 gen_v9.py <out> [name ...]   # clay terrazzo facet seigaiha lake strata
```

## Live wallpapers

The `(live)` packages (`Maze-Pulse`, `Maze-Rain`, `Maze-Orbit`, `Maze-Scan`,
`Maze-Depth`, `Maze-Wave`, `Maze-Dust-Live`, `Maze-Neon`,
`Maze-Caustics`, `Maze-Weave`, `Maze-Radar`) are seamless 1920×1080 H.264
loops. Video is decoded by the GPU and paused by the plugin whenever a window
covers the desktop, so it is the lightest way to animate the wallpaper. They
are generated, not hand-made:

```sh
cd design/wallpapers/live
python3 live2d.py ../adaylar-live          # review stills + contact sheet
python3 render_live.py [name ...]          # videos -> maze-wallpaper-collection/usr/share/wallpapers
```

`Maze-Monolith`, `Maze-Rings`, `Maze-Meander` and `Maze-Pixel` are 16-second
loops rendered in Blender (Cycles, GPU) from the same vector geometry as their
SVG designs; each one carries the Maze mark:

```sh
cd design/wallpapers/live-svg
blender -b -P live_blender.py -- monolit render/monolit   # also: halka, kivrim, piksel
python3 encode_live.py             # frames -> H.264, checks the loop
python3 encode_live.py --install   # -> maze-wallpaper-collection/usr/share/wallpapers
```

Dust also ships as a still: `Maze-Dust` ("Maze Dust") is a 2560×1440 PNG of
the same design (`python3 live2d.py <out> dust`), and its video lives in
`Maze-Dust-Live`.

## Installation

> **Part of Maze Linux.** Every Maze Linux system already has it (pulled in by `maze-branding`). It is built around Maze's own system layout, so installing it on another distribution is not supported.

### From the Maze repository

**On Maze Linux** the repository is already configured:

```bash
sudo pacman -S maze-wallpaper-collection
```

**On Arch Linux and Arch-based distributions**, add the repository once:

1. Import and trust the Maze signing key:

   ```bash
   curl -O https://mazerepo.berkkucukk.com.tr/packages/mazelinux.gpg
   gpg --show-keys --with-fingerprint mazelinux.gpg
   sudo pacman-key --add mazelinux.gpg
   sudo pacman-key --lsign-key 7C4D515A6B930CB04794CEF6147C8159B3E2EE5F
   ```

   The fingerprint `gpg` prints must be `7C4D 515A 6B93 0CB0 4794  CEF6 147C 8159 B3E2 EE5F`.

2. Add the repository to the end of `/etc/pacman.conf`:

   ```ini
   [mazelinux]
   SigLevel = Required DatabaseOptional
   Server = https://mazerepo.berkkucukk.com.tr/packages
   ```

3. Sync and install:

   ```bash
   sudo pacman -Syu maze-wallpaper-collection
   ```

Optionally install `mazelinux-keyring` as well; it keeps the signing key up to date through pacman.

Remove with `sudo pacman -Rns maze-wallpaper-collection`.

### Build from source

```bash
sudo pacman -S --needed base-devel git
git clone https://github.com/berk-kucuk/maze-wallpaper-collection.git
cd maze-wallpaper-collection
makepkg -si
```

## Layout & building

```
maze-wallpaper-collection/
├── PKGBUILD  build.sh  README.md
├── design/            # generators
└── maze-wallpaper-collection/   # payload: verbatim mirror of the target filesystem
    └── usr/share/wallpapers/Maze*/
```

```sh
./build.sh
```

## License

Copyright © 2026 Berk Küçük

The wallpapers are released under CC BY-SA 4.0 (see each `metadata.json`), the
generator scripts under the GNU General Public License v3.0, see [LICENSE](LICENSE).
