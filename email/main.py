import json
import logging

import redis

from mailing import Mailer
from models import EmailMessage
from renderer import render
from settings import settings

log = logging.getLogger(__name__)


def run_worker(client: redis.Redis, mailer: Mailer) -> None:
    log.info("Entering Worker Loop")
    while True:
        metadata = client.brpop("alarm_queue", timeout=15)
        if metadata is None:
            log.debug("Timeout reached, trying again...")
            continue

        message_info = json.loads(metadata[1])
        if message_info["type"] != "EMAIL":
            log.debug("Message type is not email, ignoring it.")
            continue

        message_id = message_info["id"]
        log.info("Processing email message ID: %s", message_id)
        email_type, locale, variables = client.hmget(
            f"message:email: {message_id}", ("type", "locale", "variables")
        )
        if email_type is None or locale is None or variables is None:
            raise ValueError(f"Missing Redis email fields for message {message_id}")

        message = EmailMessage(
            id=message_id,
            recipient_id=message_info["recipient_id"],
            type=email_type,
            locale=locale,
            variables=json.loads(variables),
        )
        email = render(message, brand_name=settings.brand_name)
        mailer.send(message.variables["email"], email.subject, email.html, email.text)
        log.info("Sent email message %s (%s, %s)", message.id, message.type, email.locale)


def main() -> None:
    logging.basicConfig(
        level=logging.DEBUG if settings.debug else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    mailer = Mailer()
    try:
        with redis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            db=0,
            socket_timeout=20,
            socket_connect_timeout=5,
            socket_keepalive=True,
            health_check_interval=30,
            password=settings.redis_password or None,
            decode_responses=True,
        ) as client:
            run_worker(client, mailer)
    finally:
        mailer.close()


if __name__ == "__main__":
    main()
