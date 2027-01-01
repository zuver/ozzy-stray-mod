#!/bin/bash
# dress.sh: compiles and cooks the piece that dresses the player's cat while Stray runs. Run build.sh first
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"; P="$OZZY_HOME/build/dress"; M=Content/Character/Cat/Mesh; export MSYS_NO_PATHCONV=1
rm -rf "$P"/{Source,Content,Saved/Cooked}; mkdir -p "$P/$M"; cp -r "$REPO/dress/." "$P/"; cp -r Hk_project/Config "$P/"; cp "Hk_project/$M/SKL_Cat.uasset" "$P/$M/" || exit 1
"$BP" tools/joints.py > logs/joints.log || { echo 'FAILED: see logs/joints.log'; exit 1; }
"$OZZY_UE/Engine/Binaries/DotNET/UnrealBuildTool.exe" Hk_projectEditor Win64 Development "-project=$P/Hk_project.uproject" -NoHotReloadFromIDE "-log=$OZZY_HOME/logs/compile_full.log" > logs/compile.log 2>&1 || { echo 'NOT COMPILED: see logs/compile.log'; exit 1; }
timeout 300 "$UBIN/UE4Editor-Cmd.exe" "$P/Hk_project.uproject" -run=OzzyMake "-bones=$OZZY_HOME/build/joints.txt" -unattended -nullrhi -nosplash -stdout > logs/make.log 2>&1; grep -q 'OZZY MADE, graph faults 0' logs/make.log || { echo 'NOT MADE: see logs/make.log'; exit 1; }
timeout 300 "$UBIN/UE4Editor-Cmd.exe" "$P/Hk_project.uproject" -run=cook -targetplatform=WindowsNoEditor -unversioned "-cookdir=$P/Content/Technical" "-cookdir=$P/Content/Character" -unattended -nullrhi -stdout > logs/dresscook.log 2>&1; grep -E 'Error:|Success' logs/dresscook.log | tail -2 | cut -c30-
