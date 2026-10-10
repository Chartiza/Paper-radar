import re

from src.openalex import (
    search_author,
    fetch_author_papers,
)
from src.normalize import normalize_openalex_paper


def safe_filename(text):
    """
    Convert text into a safe filename.
    """

    text = text.strip()
    text = re.sub(r"[^A-Za-z0-9_-]+", "_", text)
    text = re.sub(r"_+", "_", text)

    return text.strip("_")


def get_author_candidates(name, max_results=5):
    """
    Search OpenAlex for an author name and return
    a compact list of candidate authors.

    Each candidate contains:
    - name
    - openalex_id
    - affiliations
    - works_count
    - cited_by_count
    - orcid
    """

    raw_results = search_author(name)

    candidates = []

    for author in raw_results[:max_results]:

        affiliations = []

        for affiliation in author.get(
            "affiliations",
            []
        )[:3]:

            institution = (
                affiliation
                .get("institution", {})
                .get("display_name")
            )

            if institution:
                affiliations.append(institution)

        openalex_id = (
            author.get("id", "")
            .split("/")[-1]
        )

        candidates.append(
            {
                "name": author.get(
                    "display_name",
                    "Unknown"
                ),

                "openalex_id": openalex_id,

                "affiliations": affiliations,

                "works_count": author.get(
                    "works_count",
                    0
                ),

                "cited_by_count": author.get(
                    "cited_by_count",
                    0
                ),

                "orcid": author.get(
                    "orcid"
                ),
            }
        )

    return candidates


def get_author_papers(
    author_id,
    days=183
):
    """
    Fetch and normalize papers for one OpenAlex author.

    Default:
    183 days ≈ 6 months
    """

    raw_papers = fetch_author_papers(
        author_id=author_id,
        days=days
    )

    papers = [
        normalize_openalex_paper(paper)
        for paper in raw_papers
    ]

    papers = sorted(
        papers,
        key=lambda paper: (
            paper.get("publication_date")
            or ""
        ),
        reverse=True
    )

    return papers