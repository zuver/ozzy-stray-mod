#!/bin/bash
# release.sh <version> [pack in out/]: the download for players -> out/release/Ozzy-in-Stray-<version>.zip. It holds our own work only: Stray's own files are made by the installer on the player's PC
. "$(dirname "${BASH_SOURCE[0]}")/../tools/env.sh"; I="$REPO/installer"; [ -n "$I" ] && [ -d "$I" ] || I=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); V=$1; [ -n "$V" ] || { echo "release.sh <version>"; exit 1; }
D=out/release/Ozzy-in-Stray-$V; rm -rf "$D" "$D.zip"; mkdir -p "$D/files"
grep -vE 'build/patched/' build/pack.txt > build/pack_own.txt; grep 'T_OzzyHair\.' build/pack.txt >> build/pack_own.txt      # that one is ours, only touched up after cooking
"$UPAK" "$OZZY_HOME/$D/files/OzzyCat_P.pak" -Create="$OZZY_HOME/build/pack_own.txt" > logs/release.log; a=$("$UPAK" "$OZZY_HOME/$D/files/OzzyCat_P.pak" -List | grep -c 'offset:'); [ "$a" = "$(wc -l < build/pack_own.txt)" ] || { echo "NOT PACKED, see logs/release.log"; exit 1; }
"$BP" "$I/make_changes.py" "$OZZY_STRAY_FILES/x/Hk_project/Content" build/patched "$D/files/changes.bin" | tail -1
cp "$I"/{ozzy.ps1,Kraken.cs,Pak.cs,COPYING.txt} "$D/files/"; cp "$I"/{"Install Ozzy.bat","Remove Ozzy.bat","Read me.txt"} "$D/"
grep -qaiE "$(whoami)|[A-Z]:[/\\]Users" "$D"/files/* "$D"/*.* && { echo "PERSONAL DATA in the download"; exit 1; }
"$BP" - "$D" <<'P'
import sys,os,zipfile
d=sys.argv[1]
with zipfile.ZipFile(d+'.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for r,_,fs in os.walk(d):
        for f in sorted(fs): z.write(os.path.join(r,f),os.path.relpath(os.path.join(r,f),os.path.dirname(d)))
P
echo "$D.zip: our files $a, $(($(stat -c %s "$D.zip")/1000000)) MB"
