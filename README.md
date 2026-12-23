# OVOS PHAL OAuth plugin
<!-- agent-hint
covers: what the plugin does, install, configuration and one client example
source: ovos_PHAL_plugin_oauth/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) PHAL plugin runs OAuth 2.0 authorization for skills and plugins. PHAL is the hardware and platform abstraction layer of OpenVoiceOS. A skill sends the data of its OAuth app over the message bus. The plugin receives the redirect from the provider on a local web server. It exchanges the code for tokens and stores them.

## Install

```bash
uv pip install ovos-PHAL-plugin-oauth
```

Run this command in the environment that runs `ovos-PHAL`, then restart `ovos-PHAL`. PHAL loads the plugin without more configuration.

The stable release on PyPI requires `ovos-bus-client` below 2.0. When your system has `ovos-bus-client` 2, add `--prerelease=allow`, because only a prerelease of this plugin accepts it.

The `extras` extra of `ovos-PHAL` also installs this plugin.

## Configuration

The settings are in `mycroft.conf`, in the `PHAL` section.

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-oauth": {
      "port": 36536
    }
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `port` | `36536` | The port of the callback web server. |
| `enabled` | `true` | With `false`, PHAL does not load the plugin. |

The callback web server listens on all network interfaces, over plain HTTP. For the QR code flow, a second device must reach this port, so open it in the firewall of the device. Do not make this port reachable from the internet.

## Example

This script registers an app and asks for a QR code. It runs on the OpenVoiceOS device and connects to the message bus. Replace the addresses and the client data with the values of your provider.

```python
from ovos_bus_client import MessageBusClient
from ovos_bus_client.message import Message
from ovos_utils import wait_for_exit_signal

SKILL_ID = "my-skill.me"
APP_ID = "my_app"

APP = {
    "skill_id": SKILL_ID,
    "app_id": APP_ID,
    "client_id": "my_client_id",
    "client_secret": "my_client_secret",
    "auth_endpoint": "https://example.com/auth",
    "token_endpoint": "https://example.com/auth/token",
    "scope": "",
    "shell_integration": False,
}

bus = MessageBusClient()


def register(message=None):
    bus.emit(Message("oauth.register", APP))


def show_qr(message):
    if message.data.get("skill_id") == SKILL_ID:
        # the path of a PNG file, or an error text
        print(message.data.get("qr") or message.data.get("error"))


def use_token(message):
    access_token = message.data["access_token"]
    print("received an access token")


bus.on("oauth.ping", register)
bus.on("oauth.generate.qr.response", show_qr)
bus.on(f"oauth.token.response.{SKILL_ID}_{APP_ID}", use_token)
bus.run_in_thread()
bus.connected_event.wait()

bus.wait_for_response(Message("oauth.register", APP))
bus.emit(Message("oauth.generate.qr.request",
                 {"skill_id": SKILL_ID, "app_id": APP_ID}))
wait_for_exit_signal()
```

The QR code flow sends the provider only a part of a standard authorization request. See [Connect an app](docs/connect-an-app.md#qr-code-flow) before you use it.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Connect an app](docs/connect-an-app.md) | the steps from registration to a token, the two authorization flows, and where the data is stored |
| [Bus messages](docs/bus-messages.md) | each message that the plugin listens to and sends, with its data fields |
| [PHAL in the OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/phal/) | how PHAL finds, configures and loads plugins |

## Related projects

- [ovos-PHAL](https://github.com/OpenVoiceOS/ovos-PHAL): the service that loads this plugin.
- [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager): finds PHAL plugins by their entry point.
- [ovos-shell](https://github.com/OpenVoiceOS/ovos-shell): a shell that shows the screens of this plugin.

## License

[Apache-2.0](LICENSE)
