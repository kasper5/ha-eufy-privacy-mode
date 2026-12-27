<img src="custom_components/eufy_privacy_mode/brand/icon.png" width="72" alt="">

# Eufy Privacy Mode for Home Assistant

One switch controls the physical privacy mode of a standalone **Eufy Indoor Cam E30 (T8417)** over Wi-Fi. You can use it in a dashboard or automation without a separate gateway, a permanent Node service or a computer running alongside Home Assistant.

| Switch state | Meaning |
| --- | --- |
| **On** | Privacy mode is enabled. The camera is closed. |
| **Off** | Privacy mode is disabled. The camera is open. |
| **Unavailable** | The integration could not confirm the state. Check the camera directly. |

**A connection failure can leave the camera open.** Verify privacy in the Eufy app or physically if a command fails. A previously confirmed state can become stale.

[Changes](CHANGELOG.md) · [Report a problem](https://github.com/kasper5/ha-eufy-privacy-mode/issues) · [Development and releases](CONTRIBUTING.md)

## Compatibility

- Tested with a standalone E30 on Home Assistant Core 2026.12.3 on Home Assistant OS, amd64. One camera per Home Assistant instance.
- Requires access to Eufy's cloud for authentication and connection data, plus a route from Home Assistant Core to the camera's local IPv4 address. A separate IoT network must permit that traffic.
- No live view, recording management or HomeBase support. Other camera models are unverified and rejected by setup.

## Install

1. Download a [release](https://github.com/kasper5/ha-eufy-privacy-mode/releases) or clone this repository. Copy `custom_components/eufy_privacy_mode` into `/config/custom_components/`. For a first installation you can instead run `sh install.sh` from the extracted directory in the Home Assistant terminal. It refuses to overwrite an existing folder.
2. Check the configuration and restart Home Assistant. With the HA CLI, run `ha core check && ha core restart`.
3. Open **Settings → Devices & services → Add integration → Eufy Privacy Mode**.

If HACS can access the repository, you can instead add its GitHub URL as a custom repository of type **Integration**. Restart after installation. Avoid mixing installation methods.

## Pair the camera

Use a dedicated Eufy account with shared administrator access limited to this camera. Sign in to that account in the Eufy app first and verify it can control privacy mode.

| Field | What to enter |
| --- | --- |
| Email and password | Eufy account credentials |
| Country | Two-letter account country, for example `SE` |
| Serial number | Full 16-character serial from **About device**, beginning with `T8417` |
| IP address | Current LAN IPv4 address of the camera. A DHCP reservation keeps it stable. |
| Verification code | Leave empty initially. Enter the email code if requested. CAPTCHA is unsupported. |

Setup reads the current state without changing it. In an empty room, turn the switch off, verify that the camera opens, then turn it back on and confirm that it closes. Check the entity ID in Home Assistant before using an automation.

## Example: restore privacy

In **Developer tools → Actions**, adjust the entity ID and run the following to request privacy mode.

```yaml
action: switch.turn_on
target:
  entity_id: switch.eufy_e30_privacy_mode
```

For automations, verify both the state and a fresh `confirmed_at` attribute after each command. This attribute is a Unix timestamp in seconds. Alert someone if the command fails. Avoid opening a camera automatically on restart or when a presence sensor is unavailable.

## How it works

Core installs the third-party `nodejs-wheel-binaries==24.19.0` runtime. Each operation starts a short-lived Node process and passes settings over standard input. The worker authenticates with Eufy, checks the camera identity and reads the device directly. Commands are serialized and checked against the camera's response. Changes made in the Eufy app may take about ten minutes to appear in Home Assistant.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| Login or verification error | Account country, shared access and email verification. Resolve any CAPTCHA in the official app before trying again. |
| Camera rejected | Check the full serial, administrator access and standalone Wi-Fi setup. |
| Connection or read error | Check the current IP, VLAN routing and firewall. Close any active live view and try a fresh read. |
| Runtime error | Check Core logs for `nodejs-wheel-binaries` installation errors. The Terminal app runs in a separate environment. |
| Uncertain command outcome | Check the camera in the official app. Restore privacy manually if necessary. |

## Storage and removal

Credentials are stored in the Home Assistant config entry. Authentication data is cached in `.storage/eufy_privacy_mode_session`. Protect config files and backups. Never attach credentials, tokens, serial numbers or raw device responses to issues.

Enable privacy mode in the Eufy app first. Disable dependent automations, remove the integration in Home Assistant and then remove its files using your installation method. Restart Core.

This unofficial project uses code from [Eufy Mega Security v0.1.327](https://github.com/mscodemonkey/eufy-mega-security). The [upstream MIT notice](source/LICENSE) applies to that code and is included in the worker.
