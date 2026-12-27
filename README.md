# Eufy Privacy Mode for Home Assistant

Unofficial custom integration for one standalone Eufy Indoor Cam E30 (T8417) connected directly to Wi-Fi. Experimental. Other models and HomeBase connections are unsupported.

The switch controls privacy mode. **ON closes the camera. OFF opens it.** Setup only reads state. The integration checks the camera after commands and polls every ten minutes. An unsuccessful read makes the switch unavailable. Check the Eufy app if a command fails or times out. Network failures can leave the camera open.

## Install

1. Copy the folder custom_components/eufy_privacy_mode to /config/custom_components/ on Home Assistant. Alternatively, run `sh install.sh` from the extracted archive in the Home Assistant terminal. The installer refuses to overwrite an existing directory.
2. Run `ha core check` and restart Core after a successful check.
3. Go to Settings → Devices & services → Add integration → Eufy Privacy Mode.
4. Enter your Eufy email, password, two-letter account country, full serial number and camera LAN IPv4 address. Leave the verification code empty unless prompted. CAPTCHA is unsupported.
5. Check the entity ID in Home Assistant. Test only in an empty room and verify that privacy mode is back on afterwards.

## Requirements and privacy

Designed for Home Assistant OS on amd64. Core installs the third-party Python package nodejs-wheel-binaries 24.19.0. No separate gateway is required. Each operation uses a temporary Node process, Eufy cloud authentication and direct camera access. Reserve the camera IP and allow Core to reach it.

Use a dedicated account with shared administrator access to this camera. Credentials are stored in the Home Assistant config entry. Session data is under .storage/eufy_privacy_mode_session. Protect your configuration and backups. Never commit them.

## Removal

Enable privacy mode in the Eufy app. Disable any related automations, remove the integration in Home Assistant, then remove its custom component directory and restart Core.

## Development

Run `node custom_components/eufy_privacy_mode/worker.mjs --test` for offline checks. Run `python3 -m unittest discover -s tests` with the Node wheel installed for bridge tests. These checks do not exercise live hardware or Home Assistant Core.

The worker includes code from [Eufy Mega Security v0.1.327](https://github.com/mscodemonkey/eufy-mega-security) under the MIT license. See source/LICENSE for the upstream notice. To rebuild, place source/eufy-privacy.ts in the upstream eufy_event_gateway directory with its dependencies installed and run `esbuild eufy-privacy.ts --bundle --platform=node --format=esm --outfile=worker.mjs`. Preserve the upstream license notice when distributing the bundle.
