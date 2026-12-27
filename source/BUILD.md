# Building the Eufy worker

## Build environment

- Upstream: https://github.com/mscodemonkey/eufy-mega-security
- Upstream version: v0.1.327
- Node.js: 24
- esbuild: 0.27.2
- Bundled npm dependency: jpeg-js 0.4.4 (BSD-3-Clause)

## Build instructions

Run from the root of this repository:

    REPO="$PWD"
    BUILD_DIR="$(mktemp -d)"

    git clone --depth 1 --branch v0.1.327 \
      https://github.com/mscodemonkey/eufy-mega-security.git \
      "$BUILD_DIR/upstream"

    cd "$BUILD_DIR/upstream/eufy_event_gateway"

    npm ci --ignore-scripts

    cp "$REPO/source/eufy-privacy.ts" ./eufy-privacy-audit.ts

    npx --yes esbuild@0.27.2 \
      ./eufy-privacy-audit.ts \
      --bundle \
      --platform=node \
      --format=esm \
      --target=node24 \
      --outfile="$BUILD_DIR/worker.mjs" \
      --metafile="$BUILD_DIR/metafile.json"

    node "$BUILD_DIR/worker.mjs" --test

    jq -r '.inputs | keys[]' "$BUILD_DIR/metafile.json" \
      | grep '^node_modules/' \
      | sed -E 's#^node_modules/(@[^/]+/[^/]+|[^/]+).*#\1#' \
      | sort -u

Review the dependency list, licenses and security advisories before
replacing the existing worker.

Preserve all applicable third-party license notices in the integration
directory.

The public upstream MEGA_PRESET_KEY is not a user credential.
Verify it against upstream before accepting any Gitleaks exception.

Worker self-tests do not replace testing against a physical camera.
