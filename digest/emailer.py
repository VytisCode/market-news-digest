"""Pasirinktinis el. laiško siuntimas per SMTP (pvz., Gmail su programos slaptažodžiu)."""
from __future__ import annotations

import os
import smtplib
from email.message import EmailMessage


def smtp_settings() -> dict | None:
    """Grąžina nustatymus iš aplinkos kintamųjų arba None, jei el. paštas nesukonfigūruotas."""
    user, password, to = os.getenv("SMTP_USER"), os.getenv("SMTP_PASSWORD"), os.getenv("MAIL_TO")
    if not (user and password and to):
        return None
    return {"host": os.getenv("SMTP_HOST", "smtp.gmail.com"), "port": int(os.getenv("SMTP_PORT", "465")),
            "user": user, "password": password, "to": [a.strip() for a in to.split(",") if a.strip()]}


def send(subject: str, text: str, html_body: str, settings: dict) -> None:
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = settings["user"]
    msg["To"] = ", ".join(settings["to"])
    msg.set_content(text)
    msg.add_alternative(html_body, subtype="html")
    with smtplib.SMTP_SSL(settings["host"], settings["port"], timeout=30) as s:
        s.login(settings["user"], settings["password"])
        s.send_message(msg)
