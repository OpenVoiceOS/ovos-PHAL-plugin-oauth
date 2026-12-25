# Bus messages
<!-- agent-hint
covers: the bus messages that the plugin listens to and sends, with their data fields
source: ovos_PHAL_plugin_oauth/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/connect-an-app.md
-->

This page lists the message bus interface of the plugin. In a message type, `<key>` is `<skill_id>_<app_id>`.

## Messages that the plugin listens to

| Message | Data fields | Effect |
| :--- | :--- | :--- |
| `oauth.register` | `skill_id`, `app_id`, `auth_endpoint`, `token_endpoint`, `scope`, `client_id`, `client_secret`, `shell_integration` | Stores the app. |
| `oauth.start` | `skill_id`, `app_id` | Starts the screen flow. |
| `oauth.get` | `skill_id`, `app_id` | Asks for the authorization address. |
| `oauth.refresh` | `skill_id`, `app_id` | Refreshes the stored token. |
| `ovos.shell.oauth.register.credentials` | `skill_id`, `app_id`, `client_id`, `client_secret` | Stores the client data and starts the screen flow again. |
| `oauth.get.app.host.info` | none | Asks for the address of the callback server. |
| `oauth.generate.qr.request` | `skill_id`, `app_id` | Makes a QR code. |

Send `oauth.get`, `oauth.start` and `oauth.generate.qr.request` only for a registered app.

## Messages that the plugin sends

| Message | Data fields | Sent when |
| :--- | :--- | :--- |
| `oauth.ping` | none | The plugin starts. |
| `oauth.register.response` | `munged_id`, `client_id`, `needs_creds` | The plugin stored an app. |
| `ovos.shell.oauth.start.authentication` | `url`, `skill_id`, `app_id`, `needs_credentials` | On `oauth.start` and on `ovos.shell.oauth.register.credentials`. |
| `oauth.url` | `url` | On `oauth.get`. |
| `oauth.app.host.info.response` | `host`, `port` | On `oauth.get.app.host.info`. |
| `oauth.generate.qr.response` | `skill_id`, `app_id`, `qr`, `error` | On `oauth.generate.qr.request`. |
| `ovos.shell.oauth.display.qr.code` | `skill_id`, `app_id`, `qr` | After a QR code, when `shell_integration` is `true`. |
| `oauth.refresh.response` | `result`, `client_id`, `token` | On `oauth.refresh`. |
| `oauth.token.response.<key>` | the answer of the token endpoint, with `expires_at` | The callback server received a token. |

`munged_id` is the key of the app.

`oauth.generate.qr.response` has `qr`, the path of the image, when the app has an `auth_endpoint`. If not, it has `error`, a text.

A failed refresh gives `oauth.refresh.response` with only `result`.

When the plugin cannot store an app, it writes the failure to its log. Do not wait for a reply without a time limit.

## Fields of `oauth.register`

The plugin does not check these fields.

| Field | Use |
| :--- | :--- |
| `skill_id` | The first part of the key. |
| `app_id` | The second part of the key. |
| `auth_endpoint` | The address where the user authorizes the app. |
| `token_endpoint` | The address for the token and refresh requests. |
| `scope` | The scope in the screen flow. |
| `client_id` | The client ID of the app. |
| `client_secret` | The client secret of the app. |
| `shell_integration` | With `true`, the default, a QR code also goes to the shell. |

---

[← Prev](connect-an-app.md) · [Home](index.md)
