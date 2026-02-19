"""Email sending utility – driven by packages.config settings."""

import smtplib
import ssl
from email.message import EmailMessage

from packages.config import get_settings


def send_verification_email(to_email: str, code: str) -> None:
    """Send a 6-digit verification code to the given email address."""
    settings = get_settings()
    msg = EmailMessage()
    msg["Subject"] = "Your Vogsnap Verification Code"
    msg["From"] = settings.EMAIL_USER
    msg["To"] = to_email
    msg.set_content(
        f"Your Vogsnap verification code is: {code}\n\n"
        "This code expires in 10 minutes."
    )

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, context=context) as server:
        server.login(settings.EMAIL_USER, settings.EMAIL_PASS)
        server.send_message(msg)
