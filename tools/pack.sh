#!/bin/bash
# pack.sh [name]: the finished mod -> out/name.pak, checked against the list. Run dress.sh first
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"; N="${1:-OzzyCat_P}"; "$BP" tools/ownpak.py || exit 1
"$UPAK" "$OZZY_HOME/out/$N.pak" -Create="$OZZY_HOME/build/pack.txt" > logs/pack.log
a=$("$UPAK" "$OZZY_HOME/out/$N.pak" -List | grep -c 'offset:'); b=$(wc -l < build/pack.txt); e=$(grep -c -i ' error' logs/pack.log); echo "$N: entries $a of $b, errors $e, $(stat -c %s "out/$N.pak") bytes"; [ "$a" = "$b" ] && [ "$e" = 0 ]
