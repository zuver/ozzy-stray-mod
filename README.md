# Ozzy in Stray

Play Stray (PC) as Ozzy, a real long-haired tuxedo cat. An unofficial fan mod, still in progress, so there is no download yet.

None of Stray's files are in this repo. The build takes what it needs from your own copy of the game, and the finished
`.pak` contains altered copies of some of them, so please don't share it.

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
4. Put `OzzyCat_P.pak` in `Stray/Hk_project/Content/Paks/~mods`. Delete it to remove the mod.

## Credits and licences

- The scripts are under the MIT licence (`LICENSE`).
- Ozzy's body is adapted from ["My Cat Modeled"](https://sketchfab.com/3d-models/28d33c1592e14d8b895d36a1e0dfaa5d) by lilyjoyhanna,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed: face and body shape, rig, textures, eyes and mouth. The fur is new.
- Ozzy is a real cat. Please ask before using his look (`ozzy_src/`) in another project.
- Stray is by BlueTwelve Studio and Annapurna Interactive, who have no part in this mod.
