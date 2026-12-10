#!/usr/bin/env bash
# Rasterize an SVG to PNG with headless Chrome, so slides show figures exactly as the book does.
#   tools/slides/render_svg.sh in.svg out.png [scale]
set -euo pipefail
in="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
out="$2"
scale="${3:-3}"
chrome="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# Read width/height from the root <svg> element.
read -r w h < <(python3 -c "
import re,sys
s=open(sys.argv[1]).read(4000)
m=re.search(r'viewBox=\"[\d.]+ [\d.]+ ([\d.]+) ([\d.]+)\"',s)
print(round(float(m.group(1))), round(float(m.group(2))))" "$in")
"$chrome" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor="$scale" \
  --window-size="$w,$h" --screenshot="$out" "file://$in" >/dev/null 2>&1
echo "$out (${w}x${h} @${scale}x)"
