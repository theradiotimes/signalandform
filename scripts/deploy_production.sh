#!/usr/bin/env bash
set -euo pipefail

LIVE="/var/www/signalandform"
RELEASES="/var/www/signalandform-releases"
CADDYFILE="/etc/caddy/Caddyfile"

if [[ "${1:-}" != "--dry-run" || "$#" -ne 1 ]]; then
    echo "Usage: $0 --dry-run" >&2
    exit 2
fi

echo "[AUDIT] Starting read-only production validation"

# ensure the expected filesystem structure exists
[[ -d /var/www && ! -L /var/www ]]
[[ -d "$RELEASES" && ! -L "$RELEASES" ]]
[[ -L "$LIVE" ]]

# reject unexpected symlink targets
TARGET="$(readlink "$LIVE")"

if [[ ! "$TARGET" =~ ^/var/www/signalandform-releases/[0-9a-f]{7,40}$ ]]; then
    echo "[ERROR] Unexpected production target: $TARGET" >&2
    exit 1
fi

[[ -d "$TARGET" && ! -L "$TARGET" ]]

# confirm the current release contains essential files
REQUIRED=(
    index.html
    collections/index.html
    collections/early-computing/index.html
    assets/style.css
    assets/reveal.js
    assets/kinetic.js
    assets/viewer.js
    assets/favicon.svg
)

for file in "${REQUIRED[@]}"; do
    [[ -s "$TARGET/$file" ]] || {
        echo "[ERROR] Missing or empty: $file" >&2
        exit 1
    }
done

# verify Caddy is active and uses the expected static root
systemctl is-active --quiet caddy

grep -Eq \
    '^[[:space:]]*root[[:space:]]+\*[[:space:]]+/var/www/signalandform[[:space:]]*$' \
    "$CADDYFILE"

echo "[AUDIT] Caddy active"
echo "[AUDIT] Production target: $TARGET"
echo "[AUDIT] Required files verified"
echo "[AUDIT] No changes performed"
echo "PRODUCTION DRY-RUN PASSED"
