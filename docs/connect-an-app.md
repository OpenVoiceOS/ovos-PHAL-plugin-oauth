# Connect an app
<!-- agent-hint
covers: registration, the QR code flow, the screen flow, the callback, token refresh and stored data
source: ovos_PHAL_plugin_oauth/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/bus-messages.md
-->

This page tells the author of a skill or plugin how to get a token for one OAuth app. A complete script is in the [README](../README.md#example).

## Register the app

Send `oauth.register` when your skill loads. Send it again when you receive `oauth.ping`, which the plugin sends when it starts.

```python
bus.emit(Message("oauth.register", {
    "skill_id": "my-skill.me",
    "app_id": "my_app",
    "client_id": "my_client_id",
    "client_secret": "my_client_secret",
    "auth_endpoint": "https://example.com/auth",
    "token_endpoint": "https://example.com/auth/token",
    "scope": "",
}))
```

The plugin stores the app under the key `<skill_id>_<app_id>`. Do not use `/` in either ID, because the key is one part of the callback path.

The plugin answers with `oauth.register.response`. Its `needs_creds` field is `false` only when the message has a `client_id` and a `client_secret`.

A registration replaces the stored record of the app with the values in the message. A user can enter the client ID and secret on a screen. When the skill then registers again without them, the stored values become empty.

## Choose a flow

| Flow | You send | Where the user signs in |
| :--- | :--- | :--- |
| [QR code](#qr-code-flow) | `oauth.generate.qr.request` | On a second device, for example a telephone. |
| [Screen](#screen-flow) | `oauth.start` | On the screen of the OpenVoiceOS device. |

## QR code flow

```python
bus.emit(Message("oauth.generate.qr.request",
                 {"skill_id": "my-skill.me", "app_id": "my_app"}))
```

1. The plugin builds an address from `auth_endpoint`. It adds `?`, so give an `auth_endpoint` without a query string.
2. The plugin adds `redirect_uri`, and `client_id` when the app has one. For this flow, give a `client_id`.
3. The plugin writes the QR code to a PNG file in the temporary directory of the system.
4. The plugin sends the path of that file in `oauth.generate.qr.response`.
5. When `shell_integration` is `true`, which is the default, the plugin also sends `ovos.shell.oauth.display.qr.code`. [ovos-shell](https://github.com/OpenVoiceOS/ovos-shell) shows the code when it receives this message.

The redirect address is `http://<device IP>:<port>/auth/callback/<skill_id>_<app_id>`. The second device must reach that address.

The address in the QR code has no `response_type`, `scope` or `state`. Use this flow only with a provider that accepts such a request. The values are not URL encoded.

Some providers require a `client_id` that has the host and port of the redirect address. Send `oauth.get.app.host.info` before you register. The answer, `oauth.app.host.info.response`, has `host` and `port`. Set `client_id` to `http://<host>:<port>`.

## Screen flow

```python
bus.emit(Message("oauth.start",
                 {"skill_id": "my-skill.me", "app_id": "my_app"}))
```

Register the app before you send `oauth.start`, after each start of the plugin.

The plugin builds an authorization code request with `client_id`, `redirect_uri`, `state`, `scope` and `show_dialog`. It sends the address in `ovos.shell.oauth.start.authentication`, with the field `needs_credentials`.

The redirect address of this flow has the host `0.0.0.0`, not the address of the device. A browser on a different machine cannot reach the device at that address. Use the QR code flow for that.

When `needs_credentials` is `true`, ovos-shell shows a form for the client ID and secret. The form sends `ovos.shell.oauth.register.credentials`. The plugin stores the two values and sends `ovos.shell.oauth.start.authentication` again. In this second message, `needs_credentials` stays `true`.

When `needs_credentials` is `false`, ovos-shell opens the address in a web view. ovos-shell can then send `ovos.shell.oauth.authentication.forward`. The plugin has no handler for that message ([issue 17](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-oauth/issues/17)).

To show the address in your own user interface, send `oauth.get`. The answer, `oauth.url`, has the field `url`. This address has the same redirect address, with the host `0.0.0.0`.

## Callback and token

The provider redirects the browser to `/auth/callback/<skill_id>_<app_id>` with a `code`. The plugin then does these steps:

1. It sends the code to `token_endpoint`. When the app has a client secret, it uses HTTP basic authentication.
2. It adds `expires_at` to the answer when the provider gives only `expires_in`.
3. It stores the tokens.
4. It sends `oauth.token.response.<skill_id>_<app_id>` with the tokens.
5. It returns the query parameters of the request to the browser.

The route has no error handling. A redirect without a `code` gives an HTTP error. A token answer without `expires_in` and `expires_at` also gives an HTTP error. The plugin then stores no token.

## Refresh a token

```python
reply = bus.wait_for_response(Message("oauth.refresh",
                                      {"skill_id": "my-skill.me",
                                       "app_id": "my_app"}))
```

The reply is `oauth.refresh.response`. When `result` is `Ok`, the reply also has `client_id` and `token`. When `result` is `Error`, there is no stored app or refresh token, or the provider refused the request.

The refresh request goes to `token_endpoint`. The plugin does not read a `refresh_endpoint` field.

A Python process of the same user can also read a token with `get_oauth_token`. Use [ovos-utils](https://github.com/OpenVoiceOS/ovos-utils) 0.8.5 or later for this, because an earlier release does not refresh an expired token.

The function tries to refresh an expired token. When the provider refuses the refresh, it returns the expired token, so compare `expires_at` with the time. It returns `None` when no token is stored. It also returns `None` when an expired token has no refresh token or no stored app.

```python
from ovos_utils.oauth import get_oauth_token

token = get_oauth_token("my-skill.me_my_app")
```

## Stored data

The plugin stores its data with the OAuth database classes of `ovos-utils`. The paths below are the default paths.

| File | Content |
| :--- | :--- |
| `~/.cache/mycroft/json_database/ovos_oauth_apps.json` | the data of each app, with its client secret |
| `~/.cache/mycroft/json_database/ovos_oauth.json` | the tokens of each app |

The files are in the cache directory. When you delete them, register each app and authorize it again.

---

[Home](index.md) · [Next →](bus-messages.md)
