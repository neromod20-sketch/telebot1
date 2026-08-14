"""Telegram anonymous message relay bot.

Incoming text messages are sent anonymously to the configured recipient IDs.
The Telegram token is intentionally read from the environment so it is not
stored in source control.
"""

import logging
import os

import telebot


RECIPIENT_IDS = (
    6401579337,  # صديقة 1
    1246182816,  # صديقة 2
    1435750065,  # صديقة 3
)


def build_bot() -> telebot.TeleBot:
    """Create the Telegram bot from the configured secret."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN is not configured. "
            "Add it to Replit Secrets before starting the bot."
        )

    return telebot.TeleBot(token)


bot = build_bot()


@bot.message_handler(content_types=["text"])
def handle_message(message: telebot.types.Message) -> None:
    """Send each incoming text message without identifying the sender."""
    anonymous_text = f"📩 رسالة مجهولة:\n\n{message.text or ''}"

    for recipient_id in RECIPIENT_IDS:
        try:
            bot.send_message(recipient_id, anonymous_text)
        except Exception:
            logging.exception("Could not send a message to recipient %s", recipient_id)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    logging.info("Telegram relay bot is starting")
    bot.infinity_polling(
        allowed_updates=["message"],
        skip_pending=True,
    )