#!/bin/bash
# pack.sh name: cooked files -> out/name.pak, checked against the list
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"; N="${1:-OzzyCat_P}"; CK="$OZZY_HOME/Hk_project/Saved/Cooked/WindowsNoEditor/Hk_project/Content/Character/Cat"; G=../../../Hk_project/Content; : > build/pack.txt
for f in Mesh/{SKM_Cat,Cat_Furmesh} Texture/export/{Cat_Eye_iris,CAT_Body_D,CAT_Head_D,Cat_furmesh_CO,CAT_Body_LP,CAT_Head_LP,CAT_Body_NM,CAT_Head_NM,Cat_furmesh_FurGrowth} Material/{M_OzzyHairB,M_OzzySkinB,MI_OzzyHair,M_OzzyEyeB,MI_OzzyEye,M_OzzyNone,MI_OzzyBody,MI_OzzyHead}; do for e in uasset uexp; do
    [ -f "$CK/$f.$e" ] || { echo "MISSING $f.$e, run build.sh first"; exit 1; }; echo "\"$CK/$f.$e\" \"$G/Character/Cat/$f.$e\"" >> build/pack.txt
done; done
(cd build/patched && find . -type f | sed 's#^\./##') | while read -r f; do echo "\"$OZZY_HOME/build/patched/$f\" \"$G/$f\""; done >> build/pack.txt
"$UPAK" "$OZZY_HOME/out/$N.pak" -Create="$OZZY_HOME/build/pack.txt" > logs/pack.log
a=$("$UPAK" "$OZZY_HOME/out/$N.pak" -List | grep -c 'offset:'); b=$(wc -l < build/pack.txt); e=$(grep -c -i ' error' logs/pack.log); echo "$N: entries $a of $b, errors $e, $(stat -c %s "out/$N.pak") bytes"; [ "$a" = "$b" ] && [ "$e" = 0 ]
