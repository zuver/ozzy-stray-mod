#!/bin/bash
# fit.sh: hair atlas + fit + textures (no import)
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"
fit(){ "$B" -b --python-use-system-env -P tools/fit_ozzy.py 2>&1 | grep -E 'Error|File "C:.U|line |^cards'; }
tex(){ "$B" -b build/fitted.blend --python-use-system-env -P tools/make_tex.py -- "$OZZY_STRAY_FILES/x/Hk_project/Content/Character/Cat" 2>&1 | grep -iE 'error|line '; }
[ -f build/tex/Cat_furmesh_FurGrowth.png ] || { echo "first run: making the backpack map"; fit; tex; }      # the fur is shorter under the backpack, and that map is made from the fitted skin
"$BP" tools/atlas.py 2>&1 | grep -iE "error|line "; fit; "$BP" tools/iris.py 2>&1 | grep -iE "error|line "; tex      # the hair reads its greys from the texture, so that comes first
