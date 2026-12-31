# Ozzy in Stray

Play Stray (PC) as Ozzy, a real long-haired tuxedo cat. An unofficial fan mod.

None of Stray's files are in this repo or in the download. The build and the installer take what they need from your own copy of
the game.

## Performance

Measured in the sunny garden at 1920x1080, 100% resolution scale and high settings, on a laptop with an RTX 4070 (8 GB). Average of
two runs each. Both cats held a steady 60 fps.

| Graphics card time per frame | Stray's own cat | Ozzy |
|---|---|---|
| Behind him, in the shade | 6.8 ms | 7.7 ms |
| Behind him, in the sun | 6.3 ms | 7.2 ms |
| In front of him, in the sun | 6.1 ms* | 6.4 ms |
| Running | 6.1 ms | 6.7 ms |
| Graphics memory | 1.85 GB | 2.1 GB |

At 60 fps there are 16.7 ms for each frame. Processor time is about the same for both cats.
\* The card ran about 12% slower in this one, so the real difference is probably nearer 1 ms.

## Build

Windows, with Stray, Unreal Engine 4.27, Blender 5.3 and Git Bash.

1. Copy `local.env.example` to `local.env` and set the folders that differ on your PC. Stray's archive is Oodle-compressed, which
   Unreal 4.27 can't unpack by itself, so `OZZY_OODLE` must point to an Oodle library you are allowed to use.
2. Install the Python libraries for Blender's own Python:
   `"<Blender>/5.3/python/bin/python.exe" -m pip install --target pylib -r requirements.txt`
3. Run, in order:
   ```
   bash tools/get_stray_files.sh   # copies the needed files out of your game
   bash tools/fit.sh               # fits Ozzy to Stray's cat skeleton
   bash tools/build.sh             # imports and cooks him in Unreal
   bash tools/pack.sh              # writes out/OzzyCat_P.pak
   ```
4. Put `OzzyCat_P.pak` in `Stray/Hk_project/Content/Paks/~mods`. Delete it to remove the mod. This file holds changed copies of some
   of Stray's files, so please don't share it.

To share him, run `bash installer/release.sh <version>`. It writes a zip with our own work only; its installer makes the changed
copies on the player's PC, without Oodle and without the internet.

## Credits and licences

- The scripts are under the MIT licence (`LICENSE`), except `installer/`, which is under the GPL v3 or later (`installer/COPYING.txt`)
  because it reads Stray's archive with code adapted from [ooz](https://github.com/powzix/ooz) by Powzix.
- Ozzy's body is adapted from ["My Cat Modeled"](https://sketchfab.com/3d-models/28d33c1592e14d8b895d36a1e0dfaa5d) by lilyjoyhanna,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed: face and body shape, rig, textures, eyes and mouth. The fur is new.
- Ozzy is a real cat. Please ask before using his look (`ozzy_src/`) in another project.
- Stray is by BlueTwelve Studio and Annapurna Interactive, who have no part in this mod.
