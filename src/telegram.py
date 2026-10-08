
import os
import random
import html
import requests

from collections import defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo


TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

TIMEZONE = ZoneInfo("Europe/London")


def pluralize(count, singular, plural=None):
    if plural is None:
        plural = singular + "s"

    return singular if count == 1 else plural


def paper_link(paper):
    """
    Return a clickable DOI or URL.
    """
    doi = paper.get("doi")

    if doi:
        doi = str(doi).strip()

        if doi.startswith(("https://", "http://")):
            return doi

        return f"https://doi.org/{doi}"

    return paper.get("url") or ""


def paper_identity(paper):
    """
    Unique identifier for deduplication within sections.
    """
    link = paper_link(paper)

    if link:
        return link.lower().strip()

    return (paper.get("title") or "").lower().strip()


def get_matched_authors(paper):
    """
    Support both existing matched_author and
    future matched_authors fields.
    """
    authors = paper.get("matched_authors")

    if not authors:
        authors = paper.get("matched_author")

    if not authors:
        return []

    if isinstance(authors, str):
        return [authors]

    return list(authors)


def format_paper(paper):
    """
    Format paper title as a clickable Telegram HTML link.
    """
    title = html.escape(
        str(paper.get("title") or "Untitled")
    )

    link = paper_link(paper)

    if link:
        safe_link = html.escape(
            str(link), quote=True
        )
        return f'• <a href="{safe_link}">{title}</a>'

    return f"• {title}"


def unique_papers(papers):
    """
    Remove duplicates within one section.
    """
    seen = set()
    result = []

    for paper in papers:
        key = paper_identity(paper)

        if key in seen:
            continue

        seen.add(key)
        result.append(paper)

    return result


def build_telegram_message(papers):
    """
    Build grouped Paper Radar Telegram report.
    """

    today = datetime.now(TIMEZONE).strftime(
        "%A, %d %B %Y"
    )

    header = [
        "Good morning, Researcher! ☀️",
        "",
        f"Today, {today}",
        "",
    ]

    # ---------------------------------------------
    # Nothing found
    # ---------------------------------------------

    if not papers:
        messages = [
            "The literature gods are quiet today. 💤\n"
            "Paper Radar found nothing worth disturbing "
            "your coffee for.",

            "A suspiciously peaceful morning. ☕\n"
            "No new papers matched your radar today.",

            "The academic universe is taking a day off. 🛁\n"
            "No new papers for you this morning.",
        ]

        return "\n".join(
            header + [random.choice(messages)]
        )

    # ---------------------------------------------
    # Group papers
    # ---------------------------------------------

    author_groups = defaultdict(list)
    topic_groups = defaultdict(list)
    journal_papers = []

    for paper in papers:

        # Followed authors
        if paper.get("match_author"):
            for author in get_matched_authors(paper):
                author_groups[author].append(paper)

        # Research topics
        if paper.get("match_topic"):

            for match in paper.get("topic_matches") or []:

                topic = match.get("topic", "Other")

                secondary = match.get(
                    "secondary_matches", []
                )

                label = topic

                if secondary:
                    label += (
                        " → " + ", ".join(secondary)
                    )

                topic_groups[label].append(paper)

        # Selected journals
        if paper.get("match_journal"):
            journal_papers.append(paper)

    # ---------------------------------------------
    # Build message
    # ---------------------------------------------

    lines = header + ["<b>Paper Radar found:</b>", ""]

    def append_section(heading, section_papers):
        section_papers = unique_papers(
            section_papers
        )

        if not section_papers:
            return

        lines.append(
            f"{heading} — {len(section_papers)} "
            f"{pluralize(len(section_papers), 'paper')}"
        )

        lines.append("")

        for paper in section_papers:
            lines.append(format_paper(paper))
            lines.append("")

    # ---------------------------------------------
    # 1. Followed authors
    # ---------------------------------------------

    for author, author_papers in author_groups.items():

        append_section(
            f"🦖 <b>{html.escape(str(author))}</b>",
            author_papers
        )

    # ---------------------------------------------
    # 2. Research topics
    # ---------------------------------------------

    for topic, topic_papers in topic_groups.items():

        append_section(
            f"🦠 <b>{html.escape(str(topic))}</b>",
            topic_papers
        )

    # ---------------------------------------------
    # 3. Selected journals
    # ---------------------------------------------

    append_section(
        "🌴 <b>Selected journals</b>",
        journal_papers
    )

    # Fallback for unexpected incomplete match data
    if len(lines) == len(header) + 2:
        lines.append(
            "No papers could be grouped by selection reason."
        )

    return "\n".join(lines).strip()


def send_telegram_message(message):
    """
    Send an HTML-formatted Telegram message.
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
        f"bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    )

    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }

    response = requests.post(
        url,
        data=payload,
        timeout=30
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(
            f"Telegram API error: {result}"
        )

    return result


def send_paper_radar_report(papers):
    """
    Build and send the Paper Radar report.
    """

    message = build_telegram_message(papers)

    return send_telegram_message(message)
