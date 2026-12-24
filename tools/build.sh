#!/bin/bash
# build.sh: import mesh + textures, cook, patch, verify. Run fit.sh first
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"; P="$OZZY_HOME/Hk_project"
for f in cards headwarp mouth idlepose fit_ozzy; do [ build/fitted.blend -nt tools/$f.py ] || { echo "FAILED: the model is older than tools/$f.py, run fit.sh first"; exit 1; }; done
if [ -z "$IMPORTED" ]; then   # IMPORTED=1 skips this when these same files have just been imported
printf 'import os\nfor f in ("ue_import_tex","ue_mats","ue_import_mesh"):\n    exec(open(os.environ["OZZY_HOME"]+"/tools/"+f+".py").read())\n' > build/ue_all.py
timeout 1500 "$UBIN/UE4Editor-Cmd.exe" "$P/Hk_project.uproject" -run=pythonscript -script="$OZZY_HOME"/build/ue_all.py -unattended -nullrhi -nosplash -stdout > logs/imp.log 2>&1; echo "imported $(grep -c 'Warning: OZZY' logs/imp.log) notes"; grep -E 'FAILED|Traceback|OZZY.*False|LogPython: Error' logs/imp.log | head
grep -qE 'OZZY FAIL|Traceback' logs/imp.log && { echo 'IMPORT FAILED: see logs/imp.log'; exit 1; }
fi
grep -q 'OZZY lods 3' logs/imp.log || { echo 'FAILED: the imported cat has no lighter versions for a distance, run make.sh without OZZY_LODS=0'; exit 1; }
timeout 1500 "$UBIN/UE4Editor-Cmd.exe" "$P/Hk_project.uproject" -run=cook -targetplatform=WindowsNoEditor -unversioned -cookdir="$P/Content/Character" -unattended -nullrhi -stdout > logs/cook.log 2>&1; grep -E 'Error:|Success' logs/cook.log | tail -2 | cut -c30-
"$BP" tools/patch_cooked.py "$OZZY_STRAY_FILES/x/Hk_project/Content" > logs/patch.log 2>&1; grep -E 'Error|skeleton|lighter' logs/patch.log; grep -q 'lighter coats: LODHysteresis' logs/patch.log || { echo 'PATCH FAILED: see logs/patch.log'; exit 1; }
"$BP" tools/verify.py | grep -E 'same|max rot|winding ozzy'
