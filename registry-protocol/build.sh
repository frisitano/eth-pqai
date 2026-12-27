#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 2 ]]; then
    echo "Usage: $0 INPUT_REPOSITORIES_DIR NEW_OUTPUT_DIR" >&2
    exit 2
fi

root=$(cd "$(dirname "$0")" && pwd)
inputs=$(cd "$1" && pwd)
mkdir "$2"
output=$(cd "$2" && pwd)

python3 "$root/generate.py" "$inputs" "$output/generated"
cp -R "$root/book" "$output/book-src"
mkdir "$output/deck-src"
cp "$root"/deck/{package.json,pnpm-lock.yaml,slides.md,style.css,check.mjs,index.html} "$output/deck-src"
cp -R "$root/deck/components" "$output/deck-src/components"
ln -s "$output/generated" "$output/book-src/src/generated"
mkdir -p "$output/book-src/src/patches"
cp "$root/../patches/execution-specs/protocol.patch" "$output/book-src/src/patches/execution-specs.patch"
cp "$root/../patches/consensus-specs/consensus-specs-izar.patch" "$output/book-src/src/patches/consensus-specs.patch"

python3 - "$output" <<'PY'
from pathlib import Path
import re
import sys

output = Path(sys.argv[1])
deck = output / "deck-src/slides.md"
deck.write_text(re.sub(
    r"<!-- include: ([a-z-]+\.md) -->",
    lambda match: (output / "generated" / match[1]).read_text().rstrip(),
    deck.read_text(),
))
PY

mdbook build "$output/book-src" -d "$output/site/book"
(
    cd "$output/deck-src"
    pnpm install --frozen-lockfile
    pnpm exec slidev build --base /slides/ --out "$output/site/slides"
)
