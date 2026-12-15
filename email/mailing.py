import logging
import ssl
from email.message import EmailMessage
from functools import cached_property
from smtplib import SMTP, SMTP_SSL, SMTPException, SMTPServerDisconnected

from settings import settings

log = logging.getLogger(__name__)

class Mailer:
    def __init__(self) -> None:
        self._smtp: SMTP | None = None

    @cached_property
    def _tls_context(self) -> ssl.SSLContext:
        return ssl.create_default_context()

    def close(self) -> None:
        if self._smtp is not None:
            smtp, self._smtp = self._smtp, None
            smtp.close()

    def _connection(self) -> SMTP:
        if self._smtp is not None:
            try:
                status, _ = self._smtp.noop()
            except SMTPServerDisconnected:
                log.debug("SMTP connection closed before send; reconnecting")
            else:
                if status == 250:
                    return self._smtp
                log.warning("SMTP NOOP returned %s; reconnecting", status)
            self.close()

        if settings.smtp_ssl:
            smtp = SMTP_SSL(
                host=settings.smtp_host, port=settings.smtp_port,
                timeout=30, context=self._tls_context,
            )
        else:
            smtp = SMTP(host=settings.smtp_host, port=settings.smtp_port, timeout=30)

        try:
            if not settings.smtp_ssl:
                smtp.starttls(context=self._tls_context)
            smtp.login(settings.smtp_user, settings.smtp_password)
        except (OSError, SMTPException):
            smtp.close()
            raise
        self._smtp = smtp
        return smtp

    def send(self, to: str, subject: str, html: str, text: str) -> None:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = settings.smtp_from
        msg["To"] = to
        msg.set_content(text)
        msg.add_alternative(html, subtype="html")

        self._connection().send_message(msg)
