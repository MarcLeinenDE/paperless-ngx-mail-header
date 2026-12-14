# Paperless-ngx Mail Header

A lightweight, unofficial **Paperless-ngx 3** parser extension for the **"HTML only"** email layout. It adds the email's **sender, recipient, date and subject** above the original HTML in the generated PDF, while leaving the rest of email processing to Paperless's native parser.

> [!IMPORTANT]
> This is an independent community extension. It is not affiliated with, endorsed by, or officially supported by Paperless-ngx.

## Why this plugin?

Paperless-ngx already includes email headers when it generates the **text version** of a message. So why use a plugin?

The difference is the **"HTML only"** layout in Paperless mail rules:

- **"Text, then HTML"** includes the email metadata, but also adds a text representation of the message. Depending on the email, this can duplicate the content in the PDF.
- **"HTML only"** preserves the original HTML layout, images and formatting without that additional text section, but the usual email header is missing.

**This plugin fills that specific gap.** It adds just **From, To, Date and Subject** above the HTML body. Paperless still handles the original email, attachment extraction, conversion, indexing and workflows through its native processing.

If you're happy with Paperless's existing email output, you probably don't need this plugin.

![Anonymized example of the PDF email header](docs/images/mail-header-example.png)

*Example generated from the actual header formatter with fictional addresses and a simulated Paperless time zone of Europe/Berlin.*

## Features

- Inserts four rows: **From**, **To**, **Date** and **Subject** by default, with German available as the first translation.
- Uses the **Paperless-configured time zone**, including daylight-saving time; defaults to UTC when no time zone is configured.
- Escapes header values before inserting HTML.
- Preserves the original HTML body without re-serializing it; native Paperless continues to render via Gotenberg.
- Leaves plain-text-only messages on the existing Paperless text-rendering path (which already includes mail headers).
- Leaves the original `.eml`, attachment filtering, OCR, PDF/A, Gotenberg handling, indexing and workflows unchanged.
- Uses the documented Paperless parser entry point, rather than modifying Paperless application files.

## Status and compatibility

| Component | State | Evidence |
| --- | --- | --- |
| Paperless-ngx `3.3.0` — production | **LIVE_VERIFIED (operator-reported)** | `0.3.1`: one real HTML newsletter import, German/Berlin; [tested versions, scope and limits](docs/production-report-0.3.1.md) |
| Paperless-ngx `3.3.0` — synthetic CI | **Real-stack verified with synthetic inputs** | `0.3.1`: English/German in Berlin, English in New York and UTC with no time-zone setting; 13 successful documents per native/plugin stack in each scenario plus matching invalid-sender rejection; [report](docs/integration-report-0.3.1.md) |
| Paperless-ngx `3.3.0` / `3.5.0` — synthetic CI | **Real-stack verified with synthetic inputs** | `0.3.2`: eight version/language/time-zone scenarios, 13 successful documents per native/plugin stack plus matching invalid-sender rejection; [report and evidence scope](docs/integration-report-0.3.2.md) |
| Paperless-ngx other 3.x releases | **Not verified** | Parser internals can change between versions |
| Unit test suite | **Unit tested** | Offline tests on Python 3.12–3.14, with a separate real-stack matrix for every shipped language plus New York and unset-time-zone scenarios |
| Plain-text-only `.eml` | **Native fallback verified** | Real PDF text/page count match the native baseline |
| HTML with PDF attachments | **Native delegation** | Real EML and separate PDF uploads verified; IMAP mail-rule extraction is outside the integration scope |

Release downloads are available on [GitHub Releases](https://github.com/MarcLeinenDE/paperless-ngx-mail-header/releases). See the [production report](docs/production-report-0.3.1.md) and [synthetic integration report](docs/integration-report-0.3.1.md) for their separate scopes, and the [changelog](CHANGELOG.md) for release history. The language setting below requires `0.3.0` or later.

## Header language

English is the default. To keep the previous German header when upgrading from `0.2.0`, set this **in the environment of the Paperless services/containers**, then restart the consumer, workers and webserver as applicable:

```ini
PAPERLESS_MAIL_HEADER_LANGUAGE=de
```

German uses **Von**, **An**, **Datum**, **Betreff** and the previous `29.10.2026, 10:15 Uhr` date style. English uses **From**, **To**, **Date**, **Subject** and `2026-10-29, 10:15`. From `0.3.1`, the time zone follows Paperless independently of language. Existing PDFs keep their import-time language and timestamp.

[View the German header example](docs/images/mail-header-example-de.png).

The setting is independent of the browser's UI language and OCR language. See [configuration](docs/configuration.md#header-language) for Docker and service-based installations.

New languages/localizations are welcome through PRs: add a complete gettext `.po` catalog and its compiled `.mo`. Catalog discovery and CI are automatic; no Python registry or workflow edit is needed. See [Contributing translations](docs/translations.md).

## Header time zone

From `0.3.1`, the plugin uses Paperless's effective `TIME_ZONE` setting, configured through `PAPERLESS_TIME_ZONE`. If unset, it uses UTC, matching Paperless. No separate plugin time-zone variable is needed.

```ini
PAPERLESS_TIME_ZONE=Europe/Berlin
```

**Upgrading from 0.3.0 or earlier:** the HTML header previously always used Europe/Berlin. Keep `PAPERLESS_TIME_ZONE=Europe/Berlin` in Paperless if you want to retain that timestamp behavior. Other configured time zones, such as `America/New_York`, now apply to the inserted header as well. See [time-zone configuration](docs/configuration.md#header-time-zone) and [0.3.1 validation](docs/integration-report-0.3.1.md).

## Installation

The extension is distributed as a Python wheel through this repository's [GitHub Releases](https://github.com/MarcLeinenDE/paperless-ngx-mail-header/releases).

### Requirements

- Paperless-ngx with parser-plugin support; verified on `3.3.0`.
- Python `3.12` or later in the environment running Paperless.
- A working native Paperless email-conversion setup with Gotenberg and Tika.

### Installing the wheel

1. Open the [latest stable release](https://github.com/MarcLeinenDE/paperless-ngx-mail-header/releases/latest).
2. Download the wheel and `SHA256SUMS.txt` from the same release. For `v0.3.2`, the wheel is `paperless_ngx_mail_header-0.3.2-py3-none-any.whl`. The published GitHub Release is authoritative for availability and final-commit evidence.
3. Verify the wheel's SHA-256 against its entry in `SHA256SUMS.txt`.
4. Install the wheel with `--no-deps` in the **same Python environment used by Paperless**.
5. Restart the Paperless processes that load the parser registry, including the consumer, workers and webserver as applicable, then verify parser selection below.

For a uv-based LXC installation using `/opt/paperless/.venv`, an example is:

```bash
sha256sum paperless_ngx_mail_header-0.3.2-py3-none-any.whl
# Compare the complete hash with the wheel entry in SHA256SUMS.txt.
uv pip install --python /opt/paperless/.venv/bin/python --no-deps ./paperless_ngx_mail_header-0.3.2-py3-none-any.whl
```

Run this in the Paperless environment after transferring the wheel and checking the interpreter path. Docker deployments should install the wheel in a derived image so it survives container replacement. Back up before updating an existing installation and keep a rollback package available.

**Do not modify mail rules just to activate the plugin.** Installation affects future parsing; existing PDFs are not automatically regenerated.

Detailed instructions:

- [Installation — LXC / community-scripts and Docker](docs/installation.md)
- [Configuration and HTML layout](docs/configuration.md)
- [Updates and rollback](docs/installation.md#updates)
- [Troubleshooting](docs/troubleshooting.md)

### Verify the installation

After installing in the correct Python environment, Paperless should log something like:

```text
Loaded third-party parser 'Paperless-ngx Mail Header' ...
Document handled by third-party parser 'Paperless-ngx Mail Header' ...
```

The plugin handles only `message/rfc822`; it does not replace PDF, raster-image or office-document parsers.

## Development

```bash
python -m pip install -e '.[test]'
python -m pytest -q
python scripts/check_translations.py
python -m pip install build
python -m build
```

Tests use test doubles instead of a live Paperless installation. A separate real Paperless/Gotenberg/Tika workflow exercises synthetic end-to-end imports; see [Testing](docs/testing.md).

## Project layout

```text
src/paperless_ngx_mail_header/  Plugin entry point and HTML formatter
tests/                         Offline regression and real-stack integration tests
docs/                          Installation, configuration, privacy and test evidence
scripts/                       Package validation and synthetic-example generation
.github/workflows/             Test, package-build and real-stack integration CI
```

### Where to start in the code

- [`pyproject.toml`](pyproject.toml) registers `MailHeaderParser` as a Paperless parser. [`parser.py`](src/paperless_ngx_mail_header/parser.py) selects EML input, delegates layout selection to Paperless and adds the header only when Paperless calls its HTML conversion hook.
- [`formatting.py`](src/paperless_ngx_mail_header/formatting.py) escapes and formats the four fields and inserts the header without rewriting the original HTML. [`i18n.py`](src/paperless_ngx_mail_header/i18n.py) discovers the bundled gettext catalogs and falls back to English if a catalog is unsupported or unreadable.
- If an upstream release changes the mail parser, start with the upstream hook signatures and [the parser contract tests](tests/test_parser.py). The native parser still renders the PDF and handles attachments.

## Privacy and security

The extension does not independently call remote services. By default, Paperless itself may call Gotenberg or Tika according to its configuration. Loading remote images is controlled **separately by Gotenberg**; enabling that feature can fetch tracking pixels or attacker-controlled URLs. See [Privacy and security](docs/privacy-security.md).

Never commit real `.eml` messages, document scans, invoices, customer IDs or live mail addresses as test samples. The example image uses fictional values.

## Contributing

Contributions are welcome under the project's documented license policy, including [new translations](docs/translations.md). Keep the plugin intentionally small, write regression tests, and distinguish *unit tested* from *live verified*. Read [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md).

## Licensing

- **Project-authored software:** GNU GPL-3.0-or-later (see [LICENSE](LICENSE)).
- **Project-authored documentation and example image:** CC BY-SA 4.0 (see [LICENSES.md](LICENSES.md) and [the canonical license text](https://creativecommons.org/licenses/by-sa/4.0/legalcode)).
- Third-party programs and dependencies keep their own copyright and licenses. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Disclaimer and no warranty

Provided **AS IS**, without warranty. This plugin depends on Paperless internals and may need updates for future releases. It does not replace secure email handling or document-integrity controls. Product names and trademarks belong to their respective owners.

## Project background and maintainer availability

This project started as a private spare-time extension for my own Paperless installation. I wanted sender, recipient, date and subject to remain visible above the HTML content of archived emails while keeping Paperless's existing mail-processing paths. I decided to publish the resulting work so that other users can benefit from it instead of having to repeat the same work from scratch.

Issues, corrections and pull requests are welcome. This is not a commercial project and there is no support or response-time commitment. I have a young child and limited spare time, so reviews and replies may sometimes take a while. Community contributions are nevertheless very welcome.

Copyright © 2026 Marc Leinen and contributors.

---

### ☕ Like this project?

If this work saved you some time or a few developer nerves, you can [buy me a coffee via PayPal](https://www.paypal.me/ccaa/). ☕😄

No obligation — a ⭐, useful issue, or contribution is equally appreciated. See [SUPPORT.md](SUPPORT.md) for details.
