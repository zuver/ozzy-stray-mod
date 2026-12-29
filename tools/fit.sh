#!/bin/bash
# fit.sh: hair atlas + fit + textures (no import)
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"
fit(){ "$B" -b --python-use-system-env -P ${FITPY:-tools/fit_ozzy.py} 2>&1 | grep -E 'Error|File "C:.U|line |^cards|^long fur|^his sides|^forelegs that|^notch in|^locks that|^lip strip facing|^throat wisps|^coat made lighter|^white hairs|^coat as his shadow|^tufts|^temples|^ruff tufts|^coat hairs over|^hairs that follow'; }
tex(){ "$B" -b build/fitted.blend --python-use-system-env -P tools/make_tex.py -- "$OZZY_STRAY_FILES/x/Hk_project/Content/Character/Cat" 2>&1 | grep -iE 'error|line '; }
[ -f build/tex/T_OzzyFurGrowth.png ] || { echo "first run: making the backpack map"; fit; tex; }      # the fur is shorter under the backpack, and that map is made from the fitted skin
sums(){ cat $(ls tools/*.py | grep -v tools/cards.py) tools/fit.sh ozzy_src/* build/eyes.npz build/tex/*.png 2>/dev/null | sha1sum; }      # everything the textures come from, and the textures; the hairs in cards.py do not change them
"$BP" tools/atlas.py 2>&1 | grep -iE "error|line "      # the hair reads its greys from the texture, so that comes first
[ "$SKIPFIT" = 1 ] || fit      # SKIPFIT=1: the model in build/ is already the one wanted
if [ "$(sums)" = "$(cat build/tex.sum 2>/dev/null)" ]; then echo "textures unchanged"; else rm -f build/tex.sum; { "$BP" tools/iris.py 2>&1 | grep -iE "error|line "; tex; } | tee logs/tex.log; [ -s logs/tex.log ] || sums > build/tex.sum; fi
