#!/bin/bash
# Build and sign the fork-specific Tomoka Relay shortcut.
# Requires macOS because Apple ships the `shortcuts sign` CLI only there.
set -euo pipefail
cd "$(dirname "$0")/.."

python3 src/build_tomoka_relay.py

file="dist/ja/Tomoka Relay.shortcut"
tmp="$(mktemp -d)/Tomoka Relay.shortcut"

shortcuts sign -i "$file" -o "$tmp" --mode anyone
mv "$tmp" "$file"

echo "Built and signed: $file"
