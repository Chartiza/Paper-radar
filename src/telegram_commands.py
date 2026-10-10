from src.author_lookup import (
    get_author_candidates,
    get_author_papers,
)


def build_author_candidates_message(name, candidates):
    """
    Build the text shown after /author NAME.
    """

    if not candidates:
        return (
            f'No OpenAlex authors found for "{name}".'
        )

    lines = [
        f'I found {len(candidates)} possible authors for "{name}":',
        "",
    ]

    for i, author in enumerate(candidates, start=1):

        affiliations = author.get("affiliations") or []

        affiliation_text = (
            ", ".join(affiliations)
            if affiliations
            else "Unknown affiliation"
        )

        lines.append(
            f"{i}. {author['name']}"
        )

        lines.append(
            f"   {affiliation_text}"
        )

        lines.append(
            f"   OpenAlex: {author['openalex_id']}"
        )

        if author.get("orcid"):
            lines.append(
                f"   ORCID: {author['orcid']}"
            )

        lines.append("")

    lines.append(
        "Choose the correct author:"
    )

    return "\n".join(lines)


def build_author_keyboard(candidates):
    """
    Build Telegram inline keyboard.

    Visible buttons:
    [ 1 ] [ 2 ] [ 3 ]

    Callback data contains the OpenAlex author ID.
    """

    buttons = []

    for i, author in enumerate(candidates, start=1):

        buttons.append(
            {
                "text": str(i),
                "callback_data": (
                    f"author:{author['openalex_id']}"
                )
            }
        )

    return {
        "inline_keyboard": [
            buttons
        ]
    }


def handle_author_command(text):
    """
    Handle messages such as:

    /author Rob Finn
    """

    parts = text.split(
        maxsplit=1
    )

    if len(parts) < 2:

        return {
            "text": (
                "Please provide an author name.\n\n"
                "Example:\n"
                "/author Rob Finn"
            ),
            "reply_markup": None,
        }

    author_name = parts[1].strip()

    candidates = get_author_candidates(
        author_name,
        max_results=5
    )

    message = build_author_candidates_message(
        author_name,
        candidates
    )

    keyboard = None

    if candidates:
        keyboard = build_author_keyboard(
            candidates
        )

    return {
        "text": message,
        "reply_markup": keyboard,
    }


def build_author_papers_message(
    author_name,
    papers,
    days=183
):
    """
    Build Telegram message containing recent papers.
    """

    if not papers:

        return (
            f"🦖 {author_name}\n\n"
            f"No papers found in the last "
            f"{days} days."
        )

    lines = [
        f"🦖 Papers by {author_name}",
        f"Last {days} days · {len(papers)} papers",
        "",
    ]

    for paper in papers:

        title = (
            paper.get("title")
            or "Untitled"
        )

        link = (
            paper.get("doi")
            or paper.get("url")
            or ""
        )

        publication_date = (
            paper.get("publication_date")
            or ""
        )

        if publication_date:
            lines.append(
                f"• {title} ({publication_date})"
            )
        else:
            lines.append(
                f"• {title}"
            )

        if link:
            lines.append(
                f"  {link}"
            )

        lines.append("")

    return "\n".join(lines)


def handle_author_selection(
    callback_data,
    author_name=None,
    days=183
):
    """
    Handle callback such as:

    author:A5104045098
    """

    if not callback_data.startswith(
        "author:"
    ):
        return None

    author_id = callback_data.split(
        ":",
        maxsplit=1
    )[1]

    papers = get_author_papers(
        author_id=author_id,
        days=days
    )

    if author_name is None:
        author_name = author_id

    return {
        "author_id": author_id,
        "papers": papers,
        "text": build_author_papers_message(
            author_name=author_name,
            papers=papers,
            days=days
        ),
    }