"""Telegram message relay bot.

The bot forwards incoming text messages to the configured recipient IDs.
The Telegram token is intentionally read from the environment so it is not
stored in source control.
"""

import logging
import os

import telebot


RECIPIENT_IDS = (
    1246182816,  # ID مالج
    6401579337,  # صديقة 1
    1435750065,  # صديقة 2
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
    """Forward each incoming text message to all configured recipients."""
    sender = message.from_user
    sender_name = (
        sender.first_name if sender and sender.first_name else "مستخدم غير معروف"
    )
    text = message.text or ""
    notification = f"رسالة جديدة من {sender_name}:\n\n{text}"

    for recipient_id in RECIPIENT_IDS:
        try:
            bot.send_message(recipient_id, notification)
        except Exception:
            logging.exception("Could not forward a message to recipient %s", recipient_id)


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