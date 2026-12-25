# OVOS PHAL OAuth plugin documentation
<!-- agent-hint
covers: the reading order of the documentation and the QR code flow at a glance
source: ovos_PHAL_plugin_oauth/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: README.md
-->

A skill gets an OAuth 2.0 token through messages on the OpenVoiceOS message bus.

This diagram shows the QR code flow. `KEY` is `<skill_id>_<app_id>`.

```mermaid
sequenceDiagram
    participant S as Skill
    participant P as OAuth plugin
    participant B as Browser of the user
    participant A as Provider
    S->>P: oauth.register
    S->>P: oauth.generate.qr.request
    P->>S: oauth.generate.qr.response (path of the QR image)
    B->>A: opens the address in the QR code
    A->>B: redirect to /auth/callback/KEY
    B->>P: request with the code
    P->>A: code to token_endpoint
    A->>P: tokens
    P->>S: oauth.token.response.KEY
```

To install the plugin and to run an example, see the [README](../README.md#install).

| Page | What you get there |
| :--- | :--- |
| [Connect an app](connect-an-app.md) | the steps from registration to a token, the two authorization flows, and where the data is stored |
| [Bus messages](bus-messages.md) | each message that the plugin listens to and sends, with its data fields |
