#!/bin/sh
set -eu
src="$(dirname "$0")/custom_components/eufy_privacy_mode"
dest="${1:-/config}"
test -f "$dest/configuration.yaml" || exit 1
mkdir -p "$dest/custom_components"
target="$dest/custom_components/eufy_privacy_mode"
if test -e "$target" || test -L "$target"; then echo "Eufy Privacy Mode finns redan. Avbryter."; exit 1; fi
for f in __init__.py manifest.json config_flow.py bridge.py worker.mjs switch.py translations/en.json translations/sv.json; do
 test -s "$src/$f" || exit 1
done
mkdir "$target"
cp -R "$src/." "$target/"
chmod -R u+rwX,go+rX "$target"
echo "Eufy Privacy Mode kopierad. Kontrollera och starta om Core."
