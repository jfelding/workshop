#!/usr/bin/env bash
# Make every photo in an images/ folder (the repo's and each project's) readable by AI agents
# and safe to publish.
#
# Agents cannot open JPEG XL (.jxl) files. macOS can, so this converts any .jxl into a
# downscaled .jpg next to it. The .jxl stays as the local original (git ignores it); the .jpg
# is what agents read and what gets committed.
#
# Then it strips EXIF and XMP from every .jpg in those folders: a phone writes where the photo
# was taken (GPS) into them, and this repo is public. The pixels are not touched.
#
#   tools/images.sh          # convert anything missing or out of date, then strip
#   tools/images.sh --force  # reconvert everything, then strip
#
# Longest edge is capped at 2000 px: plenty to read a motor label, small enough to keep
# the repository light.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MAX_EDGE=2000
force=0
[[ "${1:-}" == "--force" ]] && force=1

command -v sips >/dev/null || { echo "needs macOS 'sips' to decode .jxl" >&2; exit 1; }

dirs=()
for d in "$ROOT/images" "$ROOT"/projects/*/images; do [[ -d "$d" ]] && dirs+=("$d"); done
[[ ${#dirs[@]} -eq 0 ]] && { echo "no images/ folders"; exit 0; }

while IFS= read -r -d '' src; do
  dst="${src%.*}.jpg"
  if [[ $force -eq 0 && -f "$dst" && "$dst" -nt "$src" ]]; then
    continue
  fi
  sips -s format jpeg -s formatOptions 80 -Z "$MAX_EDGE" "$src" --out "$dst" >/dev/null
  echo "converted   ${dst#$ROOT/}  ($(du -h "$dst" | cut -f1))"
done < <(find "${dirs[@]}" -type f -iname '*.jxl' -print0)

cd "$ROOT" && uv run -q ws-photo-metadata --strip "${dirs[@]}"
