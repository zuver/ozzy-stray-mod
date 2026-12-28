#!/bin/bash
# backpack.sh: what his materials need before they are made: the map of Stray's backpack (packmap.py), the thickness of his coat (hull.py) and Stray's own setting for the backpack (ue_pack.py, packid.py). Does nothing when they are there and up to date; it has to come before ue_mats.py, because the materials keep the number that packid.py sets
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"; A=Hk_project/Content/Character/Cat; T=$A/Ozzy/T_Ozzy
[ -f $A/Fur/MC_CatFur.uasset ] && [ -f ${T}Pack.uasset ] && [ -f ${T}Hull.uasset ] && [ ! ozzy_src/packmap.npz -nt ${T}Pack.uasset ] && [ ! build/T_OzzyHull.png -nt ${T}Hull.uasset ] && exit 0
"$BP" tools/packmap.py || exit 1
timeout 400 "$UBIN/UE4Editor-Cmd.exe" "$OZZY_HOME/Hk_project/Hk_project.uproject" -run=pythonscript -script="$OZZY_HOME/tools/ue_pack.py" -unattended -nullrhi -nosplash -stdout > logs/imp_pack.log 2>&1
[ "$(grep -c "OZZY map T_Ozzy.* True" logs/imp_pack.log)" -ge 2 ] && "$BP" tools/packid.py || { echo "MAPS FAILED: see logs/imp_pack.log"; exit 1; }
