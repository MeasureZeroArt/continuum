#!/bin/bash
set -eu
cd "$(dirname "$0")"
exec 9>lock
flock -n 9 || exit 1
d=/workspace/glass-art/Continuum-20
export QA=$HOME/opt/continuum/master07/qa/bin/python
log=render-$(date -u +%Y%m%dT%H%M%S).log
exec >"$log" 2>&1
ln -sfn "$log" current.log
trap 'rc=$?; cp "$log" "$d/"; echo "$rc" > "$d/exit-code.txt"; unlink "$d/rendering"' EXIT
printf '%s\n' "$$" > "$d/rendering"
cp run.sh render.py check.py "$d/"
../b -b /workspace/glass-art/Continuum-18/Glide-Slow.blend --debug-cycles --python-exit-code 1 -P render.py
cp Glide.blend "$d/"
cd "$d"
test "$(printf '%s\n' Glide-????/SHA256SUMS | wc -l)" = 192
for dir in Glide-????;do (cd "$dir" && sha256sum --quiet -c SHA256SUMS);done
cd - >/dev/null
printf 'ALL VERIFIED\n'
