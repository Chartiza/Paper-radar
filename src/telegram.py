import os
import random
import requests
from datetime import datetime

TELEGRAM_BOT_TOKEN = os.getenv(
    "TELEGRAM_BOT_TOKEN"
)

TELEGRAM_CHAT_ID = os.getenv(
    "TELEGRAM_CHAT_ID"
)

today = datetime.now().strftime(
    "%A, %d %B %Y"
)

def pluralize(count, singular, plural=None):
    """
    Simple pluralization helper.
    """

    if plural is None:
        plural = singular + "s"

    if count == 1:
        return singular

    return plural


def paper_link(paper):
    """
    Return the best available link for a paper.
    """

    return (
        paper.get("doi")
        or paper.get("url")
        or ""
    )


def build_telegram_message(papers):
    """
    Build the compact Paper Radar Telegram message.
    """

    topic_papers = []
    author_papers = []
    journal_papers = []

    for paper in papers:

        if paper.get("match_author"):
            author_papers.append(paper)

        elif paper.get("match_topic"):
            topic_papers.append(paper)

        elif paper.get("match_journal"):
            journal_papers.append(paper)

    # --------------------------------------------------
    # Nothing found
    # --------------------------------------------------

    if not papers:

        messages = [
            (
                "Good morning, Researcher! ☀️\n\n"
                f"{today}\n"
                "The literature gods are quiet today. 💤\n"
                "Paper Radar found nothing worth "
                "disturbing your coffee for."
            ),
            (
                "Good morning, Researcher! ☀️\n\n"
                f"{today}\n"
                "A suspiciously peaceful morning. ☕\n"
                "No new papers matched your radar today."
            ),
            (
                "Good morning, Researcher! ☀️\n\n"
                f"{today}\n"
                "The academic universe is taking a day off. 🛁\n"
                "No new papers for you this morning."
            ),
        ]

        return random.choice(messages)

    # --------------------------------------------------
    # Header
    # --------------------------------------------------

    lines = []

    lines.append(
        "Good morning, Researcher! ☀️"
    )

    lines.append(
        f"{today}"
    )

    lines.append("")

    lines.append(
        "Paper Radar found:"
    )

    lines.append(
        f"🦠 {len(topic_papers)} "
        f"{pluralize(len(topic_papers), 'topic paper')}"
    )

    lines.append(
        f"🦖 {len(author_papers)} "
        f"{pluralize(len(author_papers), 'author paper')}"
    )

    lines.append(
        f"🌴 {len(journal_papers)} "
        f"{pluralize(len(journal_papers), 'selected-journal paper')}"
    )

    lines.append("")

    # --------------------------------------------------
    # Paper list
    # --------------------------------------------------

    ordered_papers = (
        topic_papers
        + author_papers
        + journal_papers
    )

    for paper in ordered_papers:

        title = (
            paper.get("title")
            or "Untitled"
        )

        link = paper_link(paper)

        if link:
            lines.append(
                f"• {title}\n  {link}\n"
            )
        else:
            lines.append(
                f"• {title}\n"
            )

    return "\n".join(lines)


def send_telegram_message(message):
    """
    Send one text message to Telegram.
    """

    if not TELEGRAM_BOT_TOKEN:
        raise ValueError(
            "TELEGRAM_BOT_TOKEN is not set"
        )

    if not TELEGRAM_CHAT_ID:
        raise ValueError(
            "TELEGRAM_CHAT_ID is not set"
        )

    url = (
        f"https://api.telegram.org/"
        f"bot{TELEGRAM_BOT_TOKEN}/"
        f"sendMessage"
    )

    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "disable_web_page_preview": True,
    }

    response = requests.post(
        url,
        data=payload,
        timeout=30
    )

    response.raise_for_status()

    return response.json()


def send_paper_radar_report(papers):
    """
    Build and send the Paper Radar Telegram report.
    """

    message = build_telegram_message(
        papers
    )

    return send_telegram_message(
        message
    )