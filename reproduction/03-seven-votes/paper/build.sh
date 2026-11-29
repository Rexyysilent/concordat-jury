#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
pandoc seven_vote_bounds.md --from=markdown+tex_math_dollars+raw_html --to=html5 --mathml -o content.html
python3 - <<'PY'
from pathlib import Path
Path('proof.html').write_text('<!doctype html><meta charset="utf-8"><style>'+Path('style.css').read_text()+'</style>'+Path('content.html').read_text())
PY
node render.cjs
