# Development

Use a virtual environment on Linux or macOS with Python 3.12. Run these commands from the repository root.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-test.txt
python -m unittest discover -s tests -v
python scripts/package.py
```

The tests use synthetic data. They do not connect to a real account or start Home Assistant. Before reporting a bug, include the integration version, Core version, platform, expected behavior and redacted steps to reproduce. Keep login data, account IDs, location details and raw device logs private.

## Releases

1. Add changes under **Unreleased** in CHANGELOG.md. For release, move the relevant bullets to a new heading such as `## 1.2.3` and set the matching version in manifest.json.
2. Run `python scripts/package.py --tag v1.2.3` with the actual version. Review the generated notes and ZIP in dist. Extract the ZIP into a temporary directory to check the custom_components layout.
3. Merge the reviewed changes into main and wait for CI. Tag that commit with the matching version and push just that tag. A push to main only runs checks.
4. The tag workflow creates a GitHub Release with the changelog section and a manual installation ZIP. GitHub Actions must be enabled and the release job must have contents write permission. Never reuse an existing release tag.

## Worker source

The offline suite also runs the bundled Node self-tests. For changes to the worker, copy source/eufy-privacy.ts into the eufy_event_gateway directory of [Eufy Mega Security](https://github.com/mscodemonkey/eufy-mega-security) v0.1.327 with its dependencies installed. Bundle it with esbuild 0.27.2.

```sh
esbuild eufy-privacy.ts --bundle --platform=node --format=esm --outfile=worker.mjs
```

Preserve the upstream MIT notice from source/LICENSE in the distributed worker. Replace custom_components/eufy_privacy_mode/worker.mjs, review the diff and rerun the tests. For hardware testing use an empty room and finish with privacy enabled.
