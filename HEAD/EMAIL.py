"""
EMAIL.py
Gmail integration for JARVIS.
Handles: Send, Search, Delete, Mark as Read
Auth: Gmail App Password (stored in .env)
"""

import os
import smtplib
import imaplib
import email
import re
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import decode_header
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env")

# ── Credentials ───────────────────────────────────────────────────────────────
GMAIL_ADDRESS     = os.getenv("GMAIL_ADDRESS", "")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "").replace(" ", "")

# Gmail IMAP/SMTP constants
IMAP_SERVER = "imap.gmail.com"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT   = 587

# ── Common contacts — add your frequent contacts here ────────────────────────
# JARVIS will resolve "send email to mom" → actual email address
CONTACTS: dict[str, str] = {
    "bhaiya":    "prakashsahoo731@gmail.com",
    "aparna mam": "aparna.m2@imerit.net",
    "admin bbsr":"admin-bbsr@imerit.net",
    "team lead":"atulya.khatua@imerit.net",
    "ash":"ashish.sa2imerit.net"
    # Add more: "name": "email@example.com"
}


# ── Helpers ───────────────────────────────────────────────────────────────────

def _check_credentials() -> bool:
    """Returns False and prints a warning if credentials are missing."""
    if not GMAIL_ADDRESS or not GMAIL_APP_PASSWORD:
        print("[EMAIL] Missing GMAIL_ADDRESS or GMAIL_APP_PASSWORD in .env")
        return False
    return True


def _connect_imap() -> imaplib.IMAP4_SSL:
    """Opens and returns an authenticated IMAP connection."""
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
    return mail


def _decode_header_value(value: str) -> str:
    """Decodes encoded email headers (handles UTF-8, base64, etc.)."""
    decoded_parts = decode_header(value)
    result = []
    for part, encoding in decoded_parts:
        if isinstance(part, bytes):
            result.append(part.decode(encoding or "utf-8", errors="replace"))
        else:
            result.append(part)
    return " ".join(result)


def _get_email_body(msg) -> str:
    """Extracts plain text body from an email message object."""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                try:
                    return part.get_payload(decode=True).decode("utf-8", errors="replace")
                except Exception:
                    return "Could not decode email body."
    else:
        try:
            return msg.get_payload(decode=True).decode("utf-8", errors="replace")
        except Exception:
            return "Could not decode email body."
    return "No readable content found."


def _resolve_contact(name_or_email: str) -> str:
    """
    Resolves a name like 'mom' to a full email address using CONTACTS dict.
    If it already looks like an email, returns it as-is.
    """
    if "@" in name_or_email:
        return name_or_email.strip()
    return CONTACTS.get(name_or_email.lower().strip(), name_or_email)


# ── Core features ─────────────────────────────────────────────────────────────

def send_email(to: str, subject: str, body: str) -> str:
    """
    Sends an email via Gmail SMTP.

    Args:
        to:      Recipient name (from CONTACTS) or full email address
        subject: Email subject line
        body:    Email body text

    Returns:
        Spoken confirmation or error message
    """
    if not _check_credentials():
        return "Sir, my email credentials are not configured. Please check the .env file."

    recipient = _resolve_contact(to)

    # Validate it resolved to an actual email
    if "@" not in recipient:
        return f"Sir, I don't have an email address for '{to}'. You may want to add them to my contacts."

    try:
        msg = MIMEMultipart()
        msg["From"]    = GMAIL_ADDRESS
        msg["To"]      = recipient
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
            server.sendmail(GMAIL_ADDRESS, recipient, msg.as_string())

        return f"Email sent to {to} with subject '{subject}', Sir."

    except smtplib.SMTPAuthenticationError:
        return "Sir, authentication failed. Please verify the App Password in your .env file."
    except Exception as e:
        return f"Sir, I couldn't send the email. Error: {e}"


def search_emails(keyword: str = "", sender: str = "", max_results: int = 5) -> str:
    """
    Searches Gmail inbox by keyword in subject or by sender.

    Args:
        keyword:     Word to search for in subject lines
        sender:      Sender name or email to filter by
        max_results: Max number of results to return (default 5)

    Returns:
        Spoken summary of matching emails
    """
    if not _check_credentials():
        return "Sir, email credentials are not configured."

    try:
        mail = _connect_imap()
        mail.select("inbox")

        # Build IMAP search query
        if sender:
            resolved = _resolve_contact(sender)
            search_query = f'(FROM "{resolved}")'
        elif keyword:
            search_query = f'(SUBJECT "{keyword}")'
        else:
            search_query = "ALL"

        _, data = mail.search(None, search_query)
        email_ids = data[0].split()

        if not email_ids:
            mail.logout()
            return f"Sir, I found no emails matching your search."

        # Get the most recent ones
        recent_ids = email_ids[-max_results:][::-1]
        results = []

        for eid in recent_ids:
            _, msg_data = mail.fetch(eid, "(RFC822)")
            msg = email.message_from_bytes(msg_data[0][1])
            subject = _decode_header_value(msg.get("Subject", "No Subject"))
            from_   = _decode_header_value(msg.get("From", "Unknown"))
            date    = msg.get("Date", "Unknown date")
            results.append(f"From {from_}, subject: {subject}, dated {date}.")

        mail.logout()

        count = len(results)
        intro = f"Sir, I found {count} email{'s' if count > 1 else ''}. "
        return intro + " ".join(results)

    except Exception as e:
        return f"Sir, I encountered an error searching your emails: {e}"


def mark_as_read(keyword: str = "", sender: str = "") -> str:
    """
    Marks matching emails as read.

    Args:
        keyword: Subject keyword to match
        sender:  Sender to match

    Returns:
        Spoken confirmation
    """
    if not _check_credentials():
        return "Sir, email credentials are not configured."

    try:
        mail = _connect_imap()
        mail.select("inbox")

        if sender:
            resolved = _resolve_contact(sender)
            search_query = f'(UNSEEN FROM "{resolved}")'
        elif keyword:
            search_query = f'(UNSEEN SUBJECT "{keyword}")'
        else:
            search_query = "UNSEEN"

        _, data = mail.search(None, search_query)
        email_ids = data[0].split()

        if not email_ids:
            mail.logout()
            return "Sir, no unread emails matched that criteria."

        for eid in email_ids:
            mail.store(eid, "+FLAGS", "\\Seen")

        mail.logout()
        return f"Marked {len(email_ids)} email{'s' if len(email_ids) > 1 else ''} as read, Sir."

    except Exception as e:
        return f"Sir, I couldn't mark emails as read. Error: {e}"


def delete_email(keyword: str = "", sender: str = "") -> str:
    """
    Moves matching emails to Trash.

    Args:
        keyword: Subject keyword to match
        sender:  Sender to match

    Returns:
        Spoken confirmation
    """
    if not _check_credentials():
        return "Sir, email credentials are not configured."

    try:
        mail = _connect_imap()
        mail.select("inbox")

        if sender:
            resolved = _resolve_contact(sender)
            search_query = f'(FROM "{resolved}")'
        elif keyword:
            search_query = f'(SUBJECT "{keyword}")'
        else:
            return "Sir, please specify a sender or subject keyword to delete emails safely."

        _, data = mail.search(None, search_query)
        email_ids = data[0].split()

        if not email_ids:
            mail.logout()
            return "Sir, no emails matched that criteria."

        for eid in email_ids:
            # Move to Trash (Gmail-specific label)
            mail.copy(eid, "[Gmail]/Trash")
            mail.store(eid, "+FLAGS", "\\Deleted")

        mail.expunge()
        mail.logout()
        return f"Deleted {len(email_ids)} email{'s' if len(email_ids) > 1 else ''}, Sir."

    except Exception as e:
        return f"Sir, I couldn't delete the emails. Error: {e}"


def get_unread_count() -> str:
    """Returns the number of unread emails in the inbox."""
    if not _check_credentials():
        return "Sir, email credentials are not configured."

    try:
        mail = _connect_imap()
        mail.select("inbox")
        _, data = mail.search(None, "UNSEEN")
        count = len(data[0].split()) if data[0] else 0
        mail.logout()

        if count == 0:
            return "Your inbox is clear, Sir. No unread emails."
        return f"You have {count} unread email{'s' if count > 1 else ''}, Sir."

    except Exception as e:
        return f"Sir, I couldn't check your inbox. Error: {e}"
