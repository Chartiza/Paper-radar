def reconstruct_abstract(inverted_index):
    if not inverted_index:
        return None

    words = []

    for word, positions in inverted_index.items():
        for position in positions:
            words.append((position, word))

    words.sort()

    return " ".join(word for _, word in words)


def normalize_openalex_paper(paper):
    authors = []

    for authorship in paper.get("authorships", []):
        author = authorship.get("author", {})
        name = author.get("display_name")

        if name:
            authors.append(name)

    primary_location = paper.get("primary_location") or {}
    source = primary_location.get("source") or {}

    abstract = reconstruct_abstract(
        paper.get("abstract_inverted_index")
    )

    return {
        "title": paper.get("title"),
        "authors": authors,
        "journal": source.get("display_name"),
        "publication_date": paper.get("publication_date"),
        "doi": paper.get("doi"),
        "url": primary_location.get("landing_page_url"),
        "openalex_id": paper.get("id"),
        "abstract": abstract,
        "source": "openalex",
    }

def normalize_biorxiv_paper(paper):
    """
    Convert a bioRxiv API record into the
    common Paper Radar paper format.
    """

    authors_raw = (
        paper.get("authors")
        or ""
    )

    authors = [
        author.strip()
        for author in authors_raw.split(";")
        if author.strip()
    ]

    doi = paper.get("doi")

    if doi:
        doi_url = (
            f"https://doi.org/{doi}"
        )
    else:
        doi_url = None

    return {
        "title": paper.get("title"),
        "authors": authors,

        "journal": "bioRxiv",

        "publication_date": (
            paper.get("date")
        ),

        "doi": doi_url,

        "url": doi_url,

        "openalex_id": None,

        "abstract": (
            paper.get("abstract")
        ),

        "source": "biorxiv",

        "category": (
            paper.get("category")
        ),

        "match_journal": False,
        "matched_journal": None,

        "match_author": False,
        "matched_author": None,

        "match_topic": False,
        "topic_matches": [],
    }