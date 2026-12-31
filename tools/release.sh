#!/bin/bash
# release.sh <version> [pack in out/]: the download for players -> out/release/Ozzy-in-Stray-<version>.zip. Only the mod and a read-me, no scripts or programs
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"; V=$1; K="out/${2:-OzzyCat_P}.pak"; [ -n "$V" ] && [ -f "$K" ] || { echo "release.sh <version> [pack in out/]"; exit 1; }
"$UPAK" "$OZZY_HOME/$K" -List | grep 'offset:' | grep -vE 'Ozz|Technical/BP_(HKPlayerCameraManager|MenuPlayerController)\.' && { echo "NOT PACKED: these files are not ours"; exit 1; }
grep -qaiE "$(whoami)|[A-Z]:[/\\]Users" "$K" && { echo "PERSONAL DATA in the download"; exit 1; }
mkdir -p out/release; "$BP" - "$K" "$REPO/dress/Read me.txt" "out/release/Ozzy-in-Stray-$V.zip" <<'P'
import sys,os,zipfile
pak,readme,out=sys.argv[1:]
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z: z.write(pak,'OzzyCat_P.pak'); z.write(readme,'Read me.txt')
print(out,os.path.getsize(out)//1000000,'MB')
P
