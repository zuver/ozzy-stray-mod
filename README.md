# Ozzy in Stray

Play Stray (PC and Mac) as Ozzy, a real long-haired tuxedo cat. An unofficial fan mod.

None of Stray's files are in this repo or in the download.

## Install

Put `OzzyCat_P.pak` in `Stray/Hk_project/Content/Paks/~mods` (make that folder if it isn't there). Delete the file to remove the mod.

On a Mac, use the Mac download (tested on an M1 with the Steam version). The folder is inside the app: right-click Stray, choose Show
Package Contents and go to `Contents/UE4/Hk_project/Content/Paks`.

A small blueprint in it dresses the player's cat as Ozzy while the game runs. All other cats keep their own looks, and the game's own
files and saves stay as they are.

## Performance

Measured in the sunny garden at 1920x1080, 100% resolution scale and high settings, on a laptop with an RTX 4070 (8 GB). Average of
two runs each. Both cats held a steady 60 fps.

| Graphics card time per frame | Stray's own cat | Ozzy |
|---|---|---|
| Behind him, in the shade | 6.8 ms | 8.2 ms |
| Behind him, in the sun | 6.3 ms | 7.6 ms |
| In front of him, in the sun | 6.1 ms* | 7.0 ms |
| Running | 6.1 ms | 7.4 ms |
| Graphics memory | 1.85 GB | 2.0 GB |

At 60 fps there are 16.7 ms for each frame. Processor time is about the same for both cats.
\* The card ran about 12% slower in this one, so the real difference is probably larger.

## Build

Windows, with Stray, Unreal Engine 4.27, Visual Studio 2022 (C++ tools 14.38), Blender 5.3 and Git Bash.

1. Copy `local.env.example` to `local.env` and set the folders that differ on your PC. Stray's archive is Oodle-compressed, which
   Unreal 4.27 can't unpack by itself, so `OZZY_OODLE` must point to an Oodle library you are allowed to use.
2. Install the Python libraries for Blender's own Python:
   `"<Blender>/5.3/python/bin/python.exe" -m pip install --target pylib -r requirements.txt`
3. Run, in order:
   ```
   bash tools/get_stray_files.sh   # copies the needed files out of your game
   bash tools/fit.sh               # fits Ozzy to Stray's cat skeleton
   bash tools/build.sh             # imports and cooks him in Unreal
   bash tools/dress.sh             # compiles the blueprint that dresses the player's cat (dress/)
   bash tools/pack.sh              # writes out/OzzyCat_P.pak
   bash tools/release.sh <version> # writes the zip for players
   ```

For the Mac version, run the last four steps with `OZZY_TARGET=MacNoEditor` set. This works on Windows without Apple's tools: the
shaders are stored as text and the Mac compiles them when the game loads.

## Credits and licences

- The scripts are under the MIT licence (`LICENSE`).
- Ozzy's body is adapted from ["My Cat Modeled"](https://sketchfab.com/3d-models/28d33c1592e14d8b895d36a1e0dfaa5d) by lilyjoyhanna,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed: face and body shape, rig, textures, eyes and mouth. The fur is new.
- Ozzy is a real cat. Please ask before using his look (`ozzy_src/`) in another project.
- Stray is by BlueTwelve Studio and Annapurna Interactive, who have no part in this mod.
