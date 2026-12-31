#!/usr/bin/env bash
# Rebuilds the 3D athlete and all his movements into public/media/athlete/. See README.md.
#   bash tools/athlete/build.sh          everything: body, clothes, movements. About 25 minutes
#   bash tools/athlete/build.sh moves    only the movements, when existing ones changed a little. About 15 minutes
#   bash tools/athlete/build.sh moves bar-curls to-low-bar-curl    only these; the rest stays as it was. A minute or two
#   bash tools/athlete/build.sh setup    first time only: installs what the tools need
set -euo pipefail
cd "$(dirname "$0")"
LIB="$PWD/lib"
if [ "${1:-}" = setup ]; then npm ci; python3 -m pip install -r requirements.txt; exit; fi
mkdir -p .work/glb && cd .work
quiet() { grep -v -E "CUEW|strands" || true; }
gcc -O3 -shared -fPIC -o rast.so "$LIB/rast.c" -lm
gcc -O3 -shared -fPIC -o zb.so "$LIB/zb.c" -lm
rm -f glb/*.glb
if [ "${1:-}" = moves ]; then
  echo "movements";                       python3 "$LIB/fit.py" moves "${@:2}" 2>&1 | quiet
else
  echo "1/5 body and clothes";            python3 "$LIB/assets.py" 2>&1 | quiet
  echo "2/5 fit him to every movement";   python3 "$LIB/fit.py" 2>&1 | grep -E "fit error|pass 4|Error|error|Killed" | grep -v CUEW
  echo "3/5 skin, shading, vest";         python3 "$LIB/bake.py" 2>&1 | grep -E "total|Error|error"; python3 "$LIB/tuck.py" 2>&1 | quiet; python3 "$LIB/vest.py"
fi
echo "4/5 write the files";             python3 "$LIB/pack.py"
echo "5/5 compress and publish";        node "$LIB/publish.mjs"
