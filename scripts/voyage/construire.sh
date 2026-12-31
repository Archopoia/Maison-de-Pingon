#!/bin/sh
# Écrit assets/voyage/voyage.js à partir de scripts/voyage/src (three.js et esbuild viennent de npm, dans un dossier de travail).
# sh scripts/voyage/construire.sh [DOSSIER_DE_TRAVAIL]
set -e
R=$(cd "$(dirname "$0")/../.." && pwd); T=${1:-$(mktemp -d)}; mkdir -p "$T"
[ -d "$T/node_modules/three" ] && [ -d "$T/node_modules/esbuild" ] || (cd "$T" && npm init -y >/dev/null && npm i --silent three@0.188 esbuild@0.28)
NODE_PATH="$T/node_modules" "$T/node_modules/.bin/esbuild" "$R/scripts/voyage/src/page.js" --bundle --minify --format=esm --target=es2021 --legal-comments=inline --charset=utf8 --outfile="$R/assets/voyage/voyage.js"
