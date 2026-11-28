#!/bin/bash
# Re-render systems into this checkout's assets/carts/: shelf passes, assets, turn, pack.
#   tools/cart3d/run.sh n64 md ...        (CART3D_SAMPLES, CART3D_TURN_SAMPLES to taste)
set -u
cd "$(dirname "$0")/../.."
export SLOT_REPO="$PWD" CART3D_ANIM="${CART3D_ANIM:-$HOME/Shared-Space/cart3d/anim}"
R="${CART3D_RENDERS:-$HOME/Shared-Space/cart3d/renders}"
PY="${CART3D_PY:-python3}"
export SLOT_TURN_FRAMES=64 SLOT_TURN_HOLD=0.5
for s in "$@"; do
  blender -b -P tools/cart3d/shelf.py -- "$s" "${CART3D_SAMPLES:-160}" "$R/$s" > "$R/$s.shelf.log" 2>&1 || { echo "FAIL shelf $s"; continue; }
  $PY tools/cart3d/post.py "$R/$s" "assets/carts/$s" || { echo "FAIL post $s"; continue; }
  rm -rf "$CART3D_ANIM/$s"
  blender -b -P tools/cart3d/turn.py -- "$s" > "$R/$s.turn.log" 2>&1 || { echo "FAIL turn $s"; continue; }
  $PY tools/cart3d/pack_turn.py "$s" --quant >> "$R/$s.turn.log" 2>&1 || { echo "FAIL pack $s"; continue; }
  [ "$s" = vectrex ] && $PY tools/cart3d/vectrex_light.py >> "$R/$s.turn.log" 2>&1
  echo "OK $s $(du -sk assets/carts/$s/insert | cut -f1)K"
done
