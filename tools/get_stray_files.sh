#!/bin/bash
# get_stray_files.sh: takes the few files the build needs out of YOUR OWN copy of Stray. They stay on your PC: never commit or share them
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"; K="$(ls "$OZZY_STRAY"/Hk_project/Content/Paks/*.pak 2>/dev/null | head -1)"
[ -f "$K" ] || { echo "Stray was not found in $OZZY_STRAY: set OZZY_STRAY in local.env"; exit 1; }
[ -f "$OZZY_OODLE" ] || { echo "set OZZY_OODLE in local.env (see README.md)"; exit 1; }
"$UPAK" "$K" -List > build/stray_list.txt
"$BP" tools/pakx.py build/stray_list.txt "$K" "$OZZY_STRAY_FILES/x" 'Content/Character/Cat/(Mesh|Texture|Fur|BP/Bp_Cat_Cinematic)|CatCine/Bp_Cat_Cinematic_|Cat_Follow/BP_CatFollow|InsideTheWall/SEQ_Intro\.|shot150/shot150\.|Gamemenu_anim\.|HK_Project_MainStart\.|Animation/CAT/Idle/CAT_(Stand|Sit|SitBalled|Sleeping)_Idle\.|Animation/CAT/Walk/CAT_WALK_NEUTRAL_SPEEDNORMAL_LOOP_L\.'
D="$OZZY_STRAY_FILES/x/Hk_project/Content"; C="$D/Character/Cat"; mkdir -p orig/Mesh orig/Anim
cp "$C"/Mesh/{SKM_Cat,Cat_Furmesh,SKL_Cat}.* orig/Mesh/ && cp "$D"/Animation/CAT/{Idle/CAT_{Stand,Sit,SitBalled,Sleeping}_Idle,Walk/CAT_WALK_NEUTRAL_SPEEDNORMAL_LOOP_L}.* orig/Anim/ && echo "ready"
