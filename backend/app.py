from pathlib import Path
import os
import re
import smtplib
from email.message import EmailMessage

from flask import Flask, jsonify, request, send_from_directory

try:
    from .content import PROFILE_DATA
except ImportError:
    from content import PROFILE_DATA


BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIST = BASE_DIR / "frontend" / "dist"

try:
    from dotenv import load_dotenv

    load_dotenv(BASE_DIR / ".env")
except ImportError:
    pass

CONTACT_TO = os.getenv("CONTACT_EMAIL_TO", "tomogolla637@gmail.com")
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

app = Flask(__name__, static_folder=str(FRONTEND_DIST), static_url_path="")


@app.get("/api/profile")
def get_profile():
    return jsonify(PROFILE_DATA)


def get_mysql_connection():
    try:
        import mysql.connector
    except ImportError as exc:
        raise RuntimeError("mysql-connector-python is not installed.") from exc

    database = os.getenv("MYSQL_DATABASE")
    user = os.getenv("MYSQL_USER")
    password = os.getenv("MYSQL_PASSWORD")

    if not database or not user or not password:
        raise RuntimeError("MYSQL_DATABASE, MYSQL_USER, and MYSQL_PASSWORD are required.")

    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=user,
        password=password,
        database=database,
        autocommit=True,
    )


def get_newsletter_table_name() -> str:
    table = os.getenv("MYSQL_NEWSLETTER_TABLE", "newsletter_subscribers")
    if not re.match(r"^[A-Za-z0-9_]+$", table):
        raise RuntimeError("MYSQL_NEWSLETTER_TABLE must contain only letters, numbers, and underscores.")
    return table


def ensure_newsletter_table(connection) -> None:
    table = get_newsletter_table_name()
    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            CREATE TABLE IF NOT EXISTS `{table}` (
                id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                email VARCHAR(255) NOT NULL,
                source VARCHAR(80) NOT NULL DEFAULT 'website_footer',
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                UNIQUE KEY uq_newsletter_email (email),
                KEY idx_newsletter_created_at (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """
        )


def save_newsletter_subscription(email: str, source: str = "website_footer") -> str:
    table = get_newsletter_table_name()
    connection = get_mysql_connection()
    try:
        ensure_newsletter_table(connection)
        with connection.cursor() as cursor:
            cursor.execute(
                f"""
                INSERT INTO `{table}` (email, source)
                VALUES (%s, %s)
                ON DUPLICATE KEY UPDATE
                    source = VALUES(source),
                    updated_at = CURRENT_TIMESTAMP
                """,
                (email, source),
            )
            return "created" if cursor.rowcount == 1 else "updated"
    finally:
        connection.close()


@app.post("/api/newsletter")
def subscribe_newsletter():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    source = str(data.get("source", "website_footer")).strip()[:80] or "website_footer"

    if not email or len(email) > 255 or not EMAIL_PATTERN.match(email):
        return {
            "success": False,
            "message": "Please enter a valid email address.",
        }, 400

    try:
        result = save_newsletter_subscription(email, source)
    except RuntimeError as exc:
        app.logger.error("Newsletter database configuration error: %s", exc)
        return {
            "success": False,
            "message": "Newsletter signup is not configured yet. Please try again later.",
        }, 500
    except Exception:
        app.logger.exception("Newsletter subscription failed")
        return {
            "success": False,
            "message": "Your subscription could not be saved right now. Please try again later.",
        }, 502

    return {
        "success": True,
        "message": (
            "You're already on the list - thanks for staying connected."
            if result == "updated"
            else "You're subscribed - thanks for joining the newsletter."
        ),
    }


def build_contact_email(data: dict) -> EmailMessage:
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    company = data.get("company", "").strip()
    website = data.get("website", "").strip()
    service = data.get("service", "").strip()
    message = data.get("message", "").strip()

    sender = os.getenv("SMTP_FROM") or os.getenv("SMTP_USERNAME")
    if not sender:
        raise RuntimeError("Email sender is not configured.")

    email_message = EmailMessage()
    email_message["Subject"] = f"New portfolio inquiry from {name}"
    email_message["From"] = sender
    email_message["To"] = CONTACT_TO
    email_message["Reply-To"] = email
    email_message.set_content(
        "\n".join(
            [
                "New inquiry from the portfolio website.",
                "",
                f"Name: {name}",
                f"Email: {email}",
                f"Company: {company or 'Not provided'}",
                f"Website: {website or 'Not provided'}",
                f"Service interest: {service or 'Not provided'}",
                "",
                "Message:",
                message,
            ]
        )
    )
    return email_message


def send_contact_email(data: dict) -> None:
    host = os.getenv("SMTP_HOST")
    username = os.getenv("SMTP_USERNAME")
    password = os.getenv("SMTP_PASSWORD")
    port = int(os.getenv("SMTP_PORT", "587"))
    use_ssl = os.getenv("SMTP_USE_SSL", "").lower() in {"1", "true", "yes"}

    if not host or not username or not password:
        raise RuntimeError("SMTP_HOST, SMTP_USERNAME, and SMTP_PASSWORD are required.")

    email_message = build_contact_email(data)

    if use_ssl:
        with smtplib.SMTP_SSL(host, port, timeout=20) as smtp:
            smtp.login(username, password)
            smtp.send_message(email_message)
    else:
        with smtplib.SMTP(host, port, timeout=20) as smtp:
            smtp.starttls()
            smtp.login(username, password)
            smtp.send_message(email_message)


@app.post("/api/contact")
def submit_contact():
    data = request.get_json(silent=True) or {}
    required_fields = ["name", "email", "message"]
    missing_fields = [field for field in required_fields if not data.get(field, "").strip()]

    if missing_fields:
        return {
            "success": False,
            "message": "Please fill in your name, email, and message.",
            "missingFields": missing_fields,
        }, 400

    try:
        send_contact_email(data)
    except RuntimeError as exc:
        app.logger.error("Contact email configuration error: %s", exc)
        return {
            "success": False,
            "message": "Email delivery is not configured yet. Please try again later.",
        }, 500
    except smtplib.SMTPException:
        app.logger.exception("Contact email delivery failed")
        return {
            "success": False,
            "message": "Your message could not be sent right now. Please try again later.",
        }, 502

    return {
        "success": True,
        "message": "Thanks - your message has been sent successfully.",
    }


@app.get("/")
def index():
    if (FRONTEND_DIST / "index.html").exists():
        return send_from_directory(FRONTEND_DIST, "index.html")

    return {
        "message": (
            "Frontend build not found yet. Run the Svelte frontend in dev mode "
            "or build it into frontend/dist."
        )
    }


@app.get("/<path:path>")
def spa(path: str):
    asset_path = FRONTEND_DIST / path
    if asset_path.exists():
        return send_from_directory(FRONTEND_DIST, path)

    if (FRONTEND_DIST / "index.html").exists():
        return send_from_directory(FRONTEND_DIST, "index.html")

    return {"message": "Frontend asset not found."}, 404


if __name__ == "__main__":
    app.run(debug=True)
