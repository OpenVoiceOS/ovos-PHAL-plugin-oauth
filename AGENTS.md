# ovos-PHAL-plugin-oauth

A PHAL plugin that runs OAuth 2.0 authorization for OpenVoiceOS skills and plugins over the message bus. `ovos-PHAL` loads it. It has no console script.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_PHAL_plugin_oauth/__init__.py` | All the code: the Flask callback route and `OAuthPlugin`. |
| `ovos_PHAL_plugin_oauth/version.py` | The version block. The release workflows write it. |
| `pyproject.toml` | Metadata, dependencies and the `opm.phal` entry point `ovos-PHAL-plugin-oauth`. |
| `docs/` | `index.md`, `connect-an-app.md`, `bus-messages.md`, `check_examples.py`. |
| `.github/workflows/` | Callers of the reusable workflows in `OpenVoiceOS/gh-automations`. |

The app and token databases are the `OAuthApplicationDatabase` and `OAuthTokenDatabase` classes of `ovos-utils`. Both use the key `<skill_id>_<app_id>`.

## Commands

The repository has no test files.

```bash
uv build                        # build-tests.yml and opm-check.yml build the package
ruff check .                    # lint.yml
python3 docs/check_examples.py  # compares the docs with the source
```

## Workflows

| File | Check |
| :--- | :--- |
| `build-tests.yml` | Builds the package and installs the wheel on several Python versions. |
| `lint.yml` | Runs `ruff check`, which only reports. Runs `actionlint` on the workflow files, and a finding fails the job. |
| `opm-check.yml` | Checks that `ovos-plugin-manager` detects the plugin. |
| `repo-health.yml` | Checks the version file, README, license and setup file. |
| `license_check.yml` | Checks the licenses of the dependencies. |
| `pip_audit.yml` | Audits the dependencies for known vulnerabilities. |
| `release-preview.yml` | Previews the release on a pull request. |
| `release_workflow.yml` | Publishes an alpha after a merge to `dev`, unless the merge changes only documentation. |
| `publish_stable.yml` | Publishes a stable release on a push to `master` or `main`. |
| `conventional-label.yml` | Labels a pull request from its conventional commit title. |

## Rules

- Branch from `dev`. Open the pull request against `dev`.
- Use a conventional commit title.
- Do not edit `version.py`.
- When you change a bus message, a data field or a config key, update `docs/`. Then run `python3 docs/check_examples.py`.
