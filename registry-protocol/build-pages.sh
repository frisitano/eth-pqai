#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
out=$(mkdir -p "$1" && cd "$1" && pwd)
site_base=${2:-/eth-pqai}
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
cp -R "$root/registry-protocol/book" "$scratch/book"
mkdir "$scratch/repos"
python3 "$root/registry-protocol/generate-pages.py" "$root" "$scratch/repos" "$scratch/book"
rm "$scratch/book/src/el-protocol-view.diff"
mdbook build "$scratch/book" -d "$out/book"

(
    cd "$root/registry-protocol/deck"
    pnpm install --frozen-lockfile
    pnpm exec slidev build pages.md --base "${site_base%/}/slides/" --out "$out/slides"
)
cat > "$out/index.html" <<'HTML'
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>System Registry and Deposit Contract</title>
<h1>System Registry and Deposit Contract</h1>
<ul>
<li><a href="book/">Read the mdBook</a></li>
<li><a href="slides/">Open the Slidev deck</a></li>
</ul>
</html>
HTML
