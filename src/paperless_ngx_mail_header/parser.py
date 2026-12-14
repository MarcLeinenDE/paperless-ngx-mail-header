"""Paperless-ngx 3 hook: only supplement the native HTML e-mail PDF view.

No custom MIME parsing, attachment conversion, OCR, PDF/A, thumbnail generation
or changes to the e-mail rule settings.
"""

from __future__ import annotations

import os
from zoneinfo import ZoneInfo

from django.conf import settings
from paperless.parsers.mail import MailDocumentParser as NativeMailDocumentParser

from .formatting import add_header_to_html, render_header
from .i18n import LANGUAGE_ENV


class MailHeaderParser(NativeMailDocumentParser):
    name = "Paperless-ngx Mail Header"
    version = "0.3.2"
    author = "Marc Leinen"
    url = "https://github.com/MarcLeinenDE/paperless-ngx-mail-header"

    @classmethod
    def score(cls, mime_type: str, filename: str, path=None) -> int | None:
        # Match *only* .eml; no competition with PDF, images, OCR or office parsers.
        if mime_type != "message/rfc822":
            return None
        return 20  # Native mail parser has score 10 in Paperless-ngx 3.

    def generate_pdf(self, mail_message, pdf_layout=None):
        # The native parser chooses the layout. Its HTML hook does not receive
        # the message, so keep it on this instance only for the delegated call.
        self._header_mail_message = mail_message
        try:
            return super().generate_pdf(mail_message, pdf_layout)
        finally:
            # Never carry a previous message into a later conversion, even on failure.
            self._header_mail_message = None

    def generate_pdf_from_html(self, orig_html, attachments, **kwargs):
        # Direct calls without a parent mail conversion keep the native HTML unchanged.
        message = getattr(self, "_header_mail_message", None)
        if message is not None:
            # Use Paperless's effective configuration, including its UTC default.
            timezone = ZoneInfo(getattr(settings, "TIME_ZONE", None) or "UTC")
            header = render_header(
                message, language=os.environ.get(LANGUAGE_ENV, "en"), timezone=timezone,
            )
            orig_html = add_header_to_html(orig_html, header)
        # Native implementation still handles scripts, inline CID assets,
        # Gotenberg, page layout and PDF/A exactly as before.
        # Forward all native options unchanged. Paperless 3.5.0 added
        # convert_to_pdfa; dropping it would break the native converter contract.
        return super().generate_pdf_from_html(orig_html, attachments, **kwargs)
