from datetime import datetime

def format_authors(authors, max_authors=5):
    """
    Format author names for compact display.

    Example:
    ['A', 'B', 'C'] -> "A, B, C"
    long list -> "A, B, C, D, E, et al."
    """

    authors = authors or []

    if not authors:
        return ""

    if len(authors) <= max_authors:
        return ", ".join(authors)

    shown = ", ".join(authors[:max_authors])

    return f"{shown}, et al."


def build_reason(paper):
    """
    Build a readable explanation of why the paper
    was included in the report.
    """

    reasons = []

    # --------------------------------------------------
    # Followed author
    # --------------------------------------------------

    if paper.get("match_author"):

        author = paper.get("matched_author")

        if author:
            reasons.append(
                f"Followed author: {author}"
            )
        else:
            reasons.append(
                "Followed author"
            )

    # --------------------------------------------------
    # Topic match
    # --------------------------------------------------

    if paper.get("match_topic"):

        topic_matches = (
            paper.get("topic_matches")
            or []
        )

        for match in topic_matches:

            topic = match.get("topic")

            primary = match.get(
                "primary_matches",
                []
            )

            secondary = match.get(
                "secondary_matches",
                []
            )

            topic_text = f"Topic: {topic}"

            if secondary:
                topic_text += (
                    " → "
                    + ", ".join(secondary)
                )

            reasons.append(topic_text)

    # --------------------------------------------------
    # Selected journal
    # --------------------------------------------------

    if paper.get("match_journal"):

        journal = paper.get(
            "matched_journal"
        )

        if journal:
            reasons.append(
                f"Selected journal: {journal}"
            )
        else:
            reasons.append(
                "Selected journal"
            )

    if not reasons:
        return ""

    # <br> works well inside Markdown tables
    return "<br>".join(reasons)


def sort_papers_by_date(papers):
    """
    Sort papers from newest to oldest.
    """

    return sorted(
        papers,
        key=lambda paper: (
            paper.get("publication_date")
            or ""
        ),
        reverse=True
    )


def generate_markdown_report(
    papers,
    lookback_days,
    weather=None,
    location=None
):
    """
    Generate the morning Paper Radar Markdown report
    with separate priority and journal tables.
    """

    lines = []

    papers = sort_papers_by_date(papers)

    # --------------------------------------------------
    # Date
    # --------------------------------------------------

    today = datetime.now().strftime(
        "%A, %d %B %Y"
    )

    # --------------------------------------------------
    # Header
    # --------------------------------------------------

    lines.append(
        "# Good morning, Researcher! ☀️"
    )

    lines.append("")

    lines.append(
        f"**{today}**"
    )

    lines.append("")

    # --------------------------------------------------
    # Weather
    # --------------------------------------------------

    if weather:

        weather_location = (
            location
            or "Your location"
        )

        weather_line = (
            f"🌤️ **{weather_location}:** "
            f"{weather['temperature']}°C · "
            f"{weather['condition']} · "
            f"feels like "
            f"{weather['feels_like']}°C · "
            f"{weather['rain_probability']}% rain · "
            f"today's high {weather['high']}°C"
        )

        lines.append(weather_line)
        lines.append("")

    # --------------------------------------------------
    # Main morning message
    # --------------------------------------------------

    paper_count = len(papers)

    if paper_count == 1:
        paper_text = "1 paper"
    else:
        paper_text = f"{paper_count} papers"

    lines.append(
        f"Your Paper Radar searched the last "
        f"**{lookback_days} days** and found "
        f"**{paper_text} worth checking**."
    )

    lines.append("")

    # --------------------------------------------------
    # Summary statistics
    # --------------------------------------------------

    author_count = sum(
        bool(paper.get("match_author"))
        for paper in papers
    )

    topic_count = sum(
        bool(paper.get("match_topic"))
        for paper in papers
    )

    journal_count = sum(
        bool(paper.get("match_journal"))
        for paper in papers
    )

    summary_parts = []

    if author_count:
        summary_parts.append(
            f"{author_count} from followed authors"
        )

    if topic_count:
        summary_parts.append(
            f"{topic_count} matched your research topics"
        )

    if journal_count:
        summary_parts.append(
            f"{journal_count} from selected journals"
        )

    if summary_parts:

        lines.append(
            "**Today’s mix:** "
            + " · ".join(summary_parts)
        )

        lines.append("")

    lines.append("---")
    lines.append("")

    # --------------------------------------------------
    # Split papers into two groups
    # --------------------------------------------------

    priority_papers = []
    journal_papers = []

    for paper in papers:

        # Topics and followed authors always go first
        if (
            paper.get("match_author")
            or paper.get("match_topic")
        ):
            priority_papers.append(paper)

        # Journal-only papers go to second table
        elif paper.get("match_journal"):
            journal_papers.append(paper)

    # --------------------------------------------------
    # Table 1: topics + followed authors
    # --------------------------------------------------

    lines.append(
        "## 🔬 Papers selected for you"
    )

    lines.append("")

    lines.append(
    "| Date | Paper title | Published at | Reason to include | Link |"
    )

    lines.append(
    "|---|---|---|---|---|"
    )

    if not priority_papers:

        lines.append(
            "| — | No topic or followed-author papers found "
            "| — | — | — |"
        )

    else:

        for paper in priority_papers:

            publication_date = (
                paper.get("publication_date")
                or ""
            )

            title = (
                paper.get("title")
                or "Untitled"
            )

            title = (
                title
                .replace("|", "\\|")
                .replace("\n", " ")
            )

            published_at = (
                paper.get("journal")
                or paper.get("source")
                or ""
            )  

            # Make preprints clearer
            if paper.get("source") == "biorxiv":
                published_at = "bioRxiv"

            published_at = (
                published_at
                .replace("|", "\\|")
                .replace("\n", " ")
            )     

            reason = build_reason(
                paper
            )

            reason = (
                reason
                .replace("|", "\\|")
                .replace("\n", " ")
            )

            doi = paper.get("doi")
            url = paper.get("url")

            link = doi or url

            if link:
                link_text = (
                    f"[Open paper]({link})"
                )
            else:
                link_text = ""

            lines.append(
                f"| {publication_date} "
                f"| {title} "
                f"| {published_at} "
                f"| {reason} "
                f"| {link_text} |"
            )

    lines.append("")
    lines.append("---")
    lines.append("")

    # --------------------------------------------------
    # Table 2: selected journals
    # --------------------------------------------------

    lines.append(
        "## 📰 Selected journals"
    )

    lines.append("")

    lines.append(
        "| Date | Paper title | Journal | Link |"
    )

    lines.append(
        "|---|---|---|---|"
    )

    if not journal_papers:

        lines.append(
            "| — | No additional journal papers found "
            "| — | — | — |"
        )

    else:

        for paper in journal_papers:

            publication_date = (
                paper.get("publication_date")
                or ""
            )

            title = (
                paper.get("title")
                or "Untitled"
            )

            title = (
                title
                .replace("|", "\\|")
                .replace("\n", " ")
            )

            journal = (
                paper.get("matched_journal")
                or paper.get("journal")
                or ""
            )

            journal = (
                journal
                .replace("|", "\\|")
                .replace("\n", " ")
            )

            doi = paper.get("doi")
            url = paper.get("url")

            link = doi or url

            if link:
                link_text = (
                    f"[Open paper]({link})"
                )
            else:
                link_text = ""

            lines.append(
                f"| {publication_date} "
                f"| {title} "
                f"| {journal} "
                f"| {link_text} |"
            )

    lines.append("")

    # --------------------------------------------------
    # Footer
    # --------------------------------------------------

    lines.append("---")
    lines.append("")

    lines.append(
        "_Paper Radar · your morning research scan_"
    )

    lines.append("")

    return "\n".join(lines)