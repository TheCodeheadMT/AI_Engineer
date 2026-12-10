#!/usr/bin/env bash
# Compile every LaTeX worksheet (student + solutions) with Tectonic and copy the
# PDFs into book/worksheets/, where the Worksheets page links to them.
#
#   tools/build_worksheets.sh          # all worksheets
#   tools/build_worksheets.sh L22      # only files starting with L22
#
# Install Tectonic once with:  brew install tectonic
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
src="$root/latex/worksheets"
out="$root/book/worksheets"
prefix="${1:-}"

command -v tectonic >/dev/null || { echo "tectonic not found: brew install tectonic" >&2; exit 1; }

shopt -s nullglob
files=("$src"/"$prefix"*.tex)
[ ${#files[@]} -gt 0 ] || { echo "no worksheets match '$prefix'" >&2; exit 1; }

for tex in "${files[@]}"; do
  name="$(basename "$tex" .tex)"
  echo "building $name"
  tectonic -Z search-path="$root/latex" --chatter minimal --outdir "$out" "$tex"
done
echo "PDFs written to book/worksheets/"
