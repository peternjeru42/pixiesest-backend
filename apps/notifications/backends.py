import base64

import requests
from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend


class ResendAPIError(RuntimeError):
    """Raised when Resend rejects an email API request."""


class EmailBackend(BaseEmailBackend):
    """Django email backend that delivers messages through Resend over HTTPS."""

    def __init__(self, fail_silently=False, **kwargs):
        super().__init__(fail_silently=fail_silently, **kwargs)
        self.api_key = settings.RESEND_API_KEY
        self.api_url = settings.RESEND_API_URL
        self.timeout = settings.RESEND_API_TIMEOUT_SECONDS

    def send_messages(self, email_messages):
        if not email_messages:
            return 0

        sent = 0
        for message in email_messages:
            if not message.recipients():
                continue
            try:
                self._send(message)
                sent += 1
            except Exception:
                if not self.fail_silently:
                    raise
        return sent

    def _send(self, message):
        if not self.api_key:
            raise ResendAPIError("RESEND_API_KEY is required to send email.")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        idempotency_key = getattr(message, "resend_idempotency_key", "")
        if idempotency_key:
            headers["Idempotency-Key"] = str(idempotency_key)[:256]

        response = requests.post(
            self.api_url,
            json=self._payload(message),
            headers=headers,
            timeout=self.timeout,
        )
        if 200 <= response.status_code < 300:
            return

        try:
            error = response.json()
            detail = error.get("message") or error.get("name") or str(error)
        except (ValueError, AttributeError):
            detail = response.text or "Unknown error"
        raise ResendAPIError(
            f"Resend API returned HTTP {response.status_code}: {detail[:500]}"
        )

    @staticmethod
    def _payload(message):
        payload = {
            "from": message.from_email or settings.DEFAULT_FROM_EMAIL,
            "to": list(message.to),
            "subject": message.subject,
            "text": message.body,
        }
        if message.cc:
            payload["cc"] = list(message.cc)
        if message.bcc:
            payload["bcc"] = list(message.bcc)
        if message.reply_to:
            payload["reply_to"] = list(message.reply_to)

        for alternative in getattr(message, "alternatives", []):
            if alternative.mimetype == "text/html":
                payload["html"] = alternative.content
                break

        attachments = []
        for attachment in message.attachments:
            if not attachment.filename:
                raise ResendAPIError("MIME attachments are not supported by the Resend backend.")
            content = attachment.content
            if isinstance(content, str):
                content = content.encode()
            attachments.append(
                {
                    "filename": attachment.filename,
                    "content": base64.b64encode(content).decode("ascii"),
                }
            )
        if attachments:
            payload["attachments"] = attachments

        return payload
