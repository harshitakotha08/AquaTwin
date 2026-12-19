import os
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import parseaddr
from pathlib import Path


def _load_dotenv_file():
    """Load simple KEY=VALUE settings from a local .env file once."""
    env_path = Path(__file__).resolve().parent / ".env"

    if not env_path.exists():
        return

    try:
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()

            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()

            if not key:
                continue

            # Remove optional matching quotes around the value.
            if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
                value = value[1:-1]

            # Do not overwrite a variable already set by Windows/environment.
            os.environ.setdefault(key, value)
    except OSError:
        pass


_load_dotenv_file()


def _get_config():
    sender = os.getenv("GMAIL_SENDER_EMAIL", "").strip()
    # Google displays App Passwords in groups; remove embedded whitespace so
    # either grouped or continuous copies authenticate consistently.
    app_password = "".join(os.getenv("GMAIL_APP_PASSWORD", "").split())
    recipient = os.getenv("GMAIL_RECIPIENT_EMAIL", "").strip()
    return sender, app_password, recipient


def _is_valid_email(address):
    if not address or address.count("@") != 1:
        return False
    display_name, parsed_address = parseaddr(address)
    return not display_name and parsed_address == address and "." in address.rsplit("@", 1)[1]



def notifications_configured():
    sender, app_password, recipient = _get_config()
    return bool(
        sender
        and app_password
        and _is_valid_email(sender)
        and _is_valid_email(recipient)
    )


def send_gmail_alert(title, message):
    """Send an aquarium alert by Gmail SMTP. Returns (success, error_message)."""
    sender, app_password, recipient = _get_config()

    if not sender or not app_password or not recipient:
        return False, "Gmail sender, App Password, or recipient is missing."
    if not _is_valid_email(sender):
        return False, "GMAIL_SENDER_EMAIL is not a valid email address."
    if not _is_valid_email(recipient):
        return False, "GMAIL_RECIPIENT_EMAIL is not a valid email address."

    try:
        email = EmailMessage()
        email["From"] = sender
        email["To"] = recipient
        email["Subject"] = title
        email.set_content(message)

        with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
            server.ehlo()
            server.starttls(context=ssl.create_default_context())
            server.ehlo()
            server.login(sender, app_password)
            refused_recipients = server.send_message(email)

        if refused_recipients:
            details = []
            for address, (code, response) in refused_recipients.items():
                if isinstance(response, bytes):
                    response = response.decode("utf-8", errors="replace")
                details.append(f"{address}: SMTP {code} {response}")
            return False, "Gmail rejected the recipient: " + "; ".join(details)

        return True, ""

    except Exception as exc:
        return False, str(exc)
