import os
import unittest
from smtplib import SMTPServerDisconnected
from unittest.mock import Mock, patch

with patch.dict(os.environ, {
    "REDIS_HOST": "localhost",
    "REDIS_PASSWORD": "test",
    "BRAND_NAME": "Test Shop",
    "SMTP_HOST": "localhost",
    "SMTP_PORT": "587",
    "SMTP_FROM": "shop@example.test",
    "SMTP_USER": "shop",
    "SMTP_PASSWORD": "test",
    "SMTP_SSL": "false",
}):
    import mailing
    import renderer
    from main import run_worker
    from models import EmailMessage, EmailType


class RendererTests(unittest.TestCase):
    def test_compiled_translations_reuse_code_not_message_data(self):
        renderer.translation_templates.cache_clear()
        self.addCleanup(renderer.translation_templates.cache_clear)

        def render_for(locale: str, name: str) -> renderer.RenderedEmail:
            return renderer.render(EmailMessage(
                id="1",
                recipient_id=1,
                type=EmailType.USER_CONFIRMATION,
                locale=locale,
                variables={"username": name, "confirm_url": "https://example.test/confirm"},
            ), brand_name="Test Shop")

        with patch.object(
            renderer.env_string, "from_string", wraps=renderer.env_string.from_string
        ) as compile_translation:
            first = render_for("en", "<Alice>")
            compiled = compile_translation.call_count
            self.assertGreater(compiled, 0)
            second = render_for("en-GB", "Bob")
            self.assertEqual(compile_translation.call_count, compiled)

        self.assertEqual(first.subject, "Verify your account, <Alice>")
        self.assertIn("&lt;Alice&gt;", first.html)
        self.assertIn("<Alice>", first.text)
        self.assertEqual(second.locale, "en")
        self.assertEqual(second.subject, "Verify your account, Bob")


class MailerTests(unittest.TestCase):
    @patch.object(mailing, "SMTP")
    @patch.object(mailing, "SMTP_SSL")
    def test_sends_and_reuses_implicit_tls_session(self, smtp_ssl, smtp):
        with patch.object(mailing, "settings", unittest.mock.Mock(
            smtp_ssl=True, smtp_host="smtp.example.test", smtp_port="465",
            smtp_user="user", smtp_password="password", smtp_from="from@example.test",
        )):
            client = smtp_ssl.return_value
            client.noop.return_value = (250, b"OK")
            mailer = mailing.Mailer()
            mailer.send("to@example.test", "First", "<p>Body</p>", "Body")
            mailer.send("to@example.test", "Second", "<p>Body</p>", "Body")
            mailer.close()

        smtp.assert_not_called()
        smtp_ssl.assert_called_once_with(
            host="smtp.example.test", port="465", timeout=30, context=mailer._tls_context,
        )
        client.starttls.assert_not_called()
        client.login.assert_called_once_with("user", "password")
        self.assertEqual(client.send_message.call_count, 2)
        client.close.assert_called_once()

    @patch.object(mailing, "SMTP")
    def test_reuses_authenticated_session_and_reconnects_before_send(self, smtp):
        first, second = Mock(), Mock()
        first.noop.side_effect = [(250, b"OK"), SMTPServerDisconnected()]
        smtp.side_effect = [first, second]

        mailer = mailing.Mailer()
        for subject in ("First", "Second", "Third"):
            mailer.send("to@example.test", subject, "<p>Body</p>", "Body")
        mailer.close()

        self.assertEqual(smtp.call_count, 2)
        first.login.assert_called_once()
        second.login.assert_called_once()
        self.assertIs(
            first.starttls.call_args.kwargs["context"],
            second.starttls.call_args.kwargs["context"],
        )
        self.assertEqual(
            [call.args[0]["Subject"] for call in first.send_message.call_args_list],
            ["First", "Second"],
        )
        msg = second.send_message.call_args.args[0]
        self.assertEqual(msg["Subject"], "Third")
        self.assertEqual([part.get_content_type() for part in msg.iter_parts()], [
            "text/plain", "text/html",
        ])
        first.close.assert_called_once()
        second.close.assert_called_once()

    @patch.object(mailing, "SMTP")
    def test_does_not_retry_an_ambiguous_send(self, smtp):
        smtp.return_value.send_message.side_effect = SMTPServerDisconnected()
        mailer = mailing.Mailer()
        self.addCleanup(mailer.close)

        with self.assertRaises(SMTPServerDisconnected):
            mailer.send("to@example.test", "Subject", "<p>Body</p>", "Body")

        smtp.assert_called_once()
        smtp.return_value.send_message.assert_called_once()


class WorkerTests(unittest.TestCase):
    def test_reads_only_the_required_redis_fields(self):
        client = Mock()
        client.brpop.side_effect = [
            ("alarm_queue", '{"type":"EMAIL","id":"1","recipient_id":2}'),
            KeyboardInterrupt,
        ]
        client.hmget.return_value = (
            "USER_CONFIRMATION", "en",
            '{"email":"to@example.test","username":"Alice","confirm_url":"https://example.test"}',
        )
        mailer = Mock()

        with self.assertRaises(KeyboardInterrupt):
            run_worker(client, mailer)

        client.hmget.assert_called_once_with("message:email: 1", ("type", "locale", "variables"))
        mailer.send.assert_called_once()
        self.assertEqual(mailer.send.call_args.args[:2], (
            "to@example.test", "Verify your account, Alice",
        ))

    def test_does_not_send_when_redis_fields_are_missing(self):
        client = Mock()
        client.brpop.return_value = ("alarm_queue", '{"type":"EMAIL","id":"1","recipient_id":2}')
        client.hmget.return_value = [None, None, None]
        mailer = Mock()

        with self.assertRaisesRegex(ValueError, "Missing Redis email fields for message 1"):
            run_worker(client, mailer)

        mailer.send.assert_not_called()
