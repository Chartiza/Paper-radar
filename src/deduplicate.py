import re


def normalize_doi(doi):
    if not doi:
        return None

    doi = doi.lower().strip()

    doi = doi.replace("https://doi.org/", "")
    doi = doi.replace("http://doi.org/", "")

    # Remove version suffixes such as .v1, .v2
    doi = re.sub(r"\.v\d+$", "", doi)

    return doi


def normalize_title(title):
    if not title:
        return None

    title = title.lower().strip()

    # Keep only letters and numbers
    title = re.sub(r"[^a-z0-9]+", " ", title)

    # Collapse repeated spaces
    title = re.sub(r"\s+", " ", title).strip()

    return title


def merge_unique_list(existing, new):
    existing = existing or []
    new = new or []

    result = list(existing)

    for item in new:
        if item not in result:
            result.append(item)

    return result


def deduplicate_by_doi(papers):
    unique = {}

    for paper in papers:

        doi = normalize_doi(
            paper.get("doi")
        )

        title = normalize_title(
            paper.get("title")
        )

        authors = paper.get("authors") or []

        first_author = None

        if authors:
            first_author = authors[0].lower().strip()

        # Preferred key = normalized DOI
        if doi:
            key = ("doi", doi)

        # Fallback = title + first author
        else:
            key = (
                "title_author",
                title,
                first_author
            )

        # First occurrence
        if key not in unique:
            unique[key] = paper.copy()
            continue

        # --------------------------------------------------
        # Merge information from duplicate record
        # --------------------------------------------------

        existing = unique[key]

        # Journal match
        if paper.get("match_journal"):
            existing["match_journal"] = True

        if paper.get("matched_journal"):
            existing["matched_journal"] = paper.get(
                "matched_journal"
            )

        # Author match
        if paper.get("match_author"):
            existing["match_author"] = True

        if paper.get("matched_author"):
            existing["matched_author"] = paper.get(
                "matched_author"
            )

        # Topic match
        if paper.get("match_topic"):
            existing["match_topic"] = True

        existing["topic_matches"] = merge_unique_list(
            existing.get("topic_matches"),
            paper.get("topic_matches")
        )

        # Keep abstract if one source has it
        if (
            not existing.get("abstract")
            and paper.get("abstract")
        ):
            existing["abstract"] = paper["abstract"]

        # Keep journal if missing
        if (
            not existing.get("journal")
            and paper.get("journal")
        ):
            existing["journal"] = paper["journal"]

        # Keep DOI if missing
        if (
            not existing.get("doi")
            and paper.get("doi")
        ):
            existing["doi"] = paper["doi"]

    return list(unique.values())