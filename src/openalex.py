import os
import time
import requests

from datetime import date, timedelta


# ==================================================
# OpenAlex configuration
# ==================================================

OPENALEX_BASE_URL = "https://api.openalex.org"

OPENALEX_API_KEY = os.getenv(
    "OPENALEX_API_KEY"
)


# ==================================================
# Helpers
# ==================================================

def add_api_key(params):
    """
    Add the OpenAlex API key to request parameters
    if the environment variable is available.
    """

    params = dict(params or {})

    if OPENALEX_API_KEY:
        params["api_key"] = OPENALEX_API_KEY

    return params


def get_with_retries(
    url,
    params=None,
    timeout=60,
    retries=3
):
    """
    Send a GET request to OpenAlex with:
    - API key support
    - retries
    - basic handling of temporary request failures

    Returns:
        requests.Response or None
    """

    params = add_api_key(params)

    for attempt in range(1, retries + 1):

        try:

            response = requests.get(
                url,
                params=params,
                timeout=timeout
            )

            response.raise_for_status()

            # Small pause between successful requests
            time.sleep(0.25)

            return response

        except requests.exceptions.RequestException as error:

            print(
                f"Request failed "
                f"(attempt {attempt}/{retries}): "
                f"{error}"
            )

            if attempt < retries:

                wait_time = 2 * attempt

                print(
                    f"Retrying in "
                    f"{wait_time} seconds..."
                )

                time.sleep(wait_time)

    return None


# ==================================================
# Abstract reconstruction
# ==================================================

def reconstruct_abstract(inverted_index):
    """
    Convert an OpenAlex abstract inverted index
    into normal text.
    """

    if not inverted_index:
        return ""

    words = []

    for word, positions in inverted_index.items():

        for position in positions:

            words.append(
                (position, word)
            )

    words.sort()

    return " ".join(
        word
        for _, word in words
    )


# ==================================================
# Fetch recent papers
# ==================================================

def fetch_recent_papers(
    days=2,
    per_page=100
):
    """
    Retrieve recent OpenAlex papers.

    Mainly useful for testing.
    """

    start_date = (
        date.today()
        - timedelta(days=days)
    )

    print(
        f"Searching papers from: "
        f"{start_date}"
    )

    url = (
        f"{OPENALEX_BASE_URL}/works"
    )

    params = {
        "filter": (
            f"from_publication_date:"
            f"{start_date}"
        ),
        "per-page": per_page,
    }

    response = get_with_retries(
        url,
        params=params
    )

    if response is None:

        print(
            "Could not retrieve recent papers."
        )

        return []

    data = response.json()

    return data.get(
        "results",
        []
    )


# ==================================================
# Journal search
# ==================================================

def search_journal(
    journal_name
):
    """
    Search OpenAlex sources by journal name.

    Useful for finding the correct OpenAlex
    source ID during configuration.
    """

    url = (
        f"{OPENALEX_BASE_URL}/sources"
    )

    params = {
        "search": journal_name,
        "per-page": 5,
    }

    response = get_with_retries(
        url,
        params=params
    )

    if response is None:

        print(
            f"Could not search for journal: "
            f"{journal_name}"
        )

        return []

    data = response.json()

    return data.get(
        "results",
        []
    )


# ==================================================
# Journal paper retrieval
# ==================================================

def fetch_journal_papers(
    source_id,
    days=2,
    per_page=100
):
    """
    Retrieve recent papers from one selected journal.
    """

    start_date = (
        date.today()
        - timedelta(days=days)
    )

    print(
        f"Searching journal papers from: "
        f"{start_date}"
    )

    source_id = (
        source_id
        .split("/")[-1]
    )

    url = (
        f"{OPENALEX_BASE_URL}/works"
    )

    params = {
        "filter": (
            f"primary_location.source.id:"
            f"{source_id},"
            f"from_publication_date:"
            f"{start_date}"
        ),
        "per-page": per_page,
    }

    response = get_with_retries(
        url,
        params=params,
        timeout=60,
        retries=3
    )

    if response is None:

        print(
            "Could not retrieve journal papers."
        )

        return []

    data = response.json()

    return data.get(
        "results",
        []
    )


# ==================================================
# Author search
# ==================================================

def search_author(
    author_name
):
    """
    Search OpenAlex authors by name.

    Useful for finding the correct OpenAlex
    author ID during configuration.
    """

    url = (
        f"{OPENALEX_BASE_URL}/authors"
    )

    params = {
        "search": author_name,
        "per-page": 5,
    }

    response = get_with_retries(
        url,
        params=params
    )

    if response is None:

        print(
            f"Could not search for author: "
            f"{author_name}"
        )

        return []

    data = response.json()

    return data.get(
        "results",
        []
    )


# ==================================================
# Author paper retrieval
# ==================================================

def fetch_author_papers(
    author_id,
    days=2,
    per_page=100
):
    """
    Retrieve recent papers from one followed author.
    """

    start_date = (
        date.today()
        - timedelta(days=days)
    )

    print(
        f"Searching author papers from: "
        f"{start_date}"
    )

    author_id = (
        author_id
        .split("/")[-1]
    )

    url = (
        f"{OPENALEX_BASE_URL}/works"
    )

    params = {
        "filter": (
            f"authorships.author.id:"
            f"{author_id},"
            f"from_publication_date:"
            f"{start_date}"
        ),
        "per-page": per_page,
    }

    response = get_with_retries(
        url,
        params=params,
        timeout=60,
        retries=3
    )

    if response is None:

        print(
            "Could not retrieve author papers."
        )

        return []

    data = response.json()

    return data.get(
        "results",
        []
    )


# ==================================================
# Topic paper retrieval
# ==================================================

def fetch_topic_papers(
    primary_keywords,
    secondary_keywords,
    days=2,
    per_page=100
):
    """
    Retrieve papers using Paper Radar topic logic:

        PRIMARY keyword
        AND
        SECONDARY keyword

    Each primary × secondary combination is
    searched separately.

    Returned papers are locally checked using
    title + abstract to ensure that both terms
    are actually present.

    Results are deduplicated using OpenAlex ID.
    """

    start_date = (
        date.today()
        - timedelta(days=days)
    )

    url = (
        f"{OPENALEX_BASE_URL}/works"
    )

    all_results = {}

    for primary in primary_keywords:

        for secondary in secondary_keywords:

            print(
                f'  Searching: '
                f'"{primary}" AND '
                f'"{secondary}"'
            )

            search_query = (
                f'"{primary}" '
                f'"{secondary}"'
            )

            cursor = "*"

            valid_ids = set()

            while cursor:

                params = {
                    "search": search_query,

                    "filter": (
                        f"from_publication_date:"
                        f"{start_date}"
                    ),

                    "per-page": per_page,

                    "cursor": cursor,
                }

                response = get_with_retries(
                    url,
                    params=params,
                    timeout=60,
                    retries=3
                )

                if response is None:

                    print(
                        "    Could not retrieve "
                        "this topic combination."
                    )

                    break

                data = response.json()

                results = data.get(
                    "results",
                    []
                )

                if not results:
                    break

                # --------------------------------------
                # Verify both keyword layers locally
                # --------------------------------------

                for paper in results:

                    title = (
                        paper.get("title")
                        or ""
                    )

                    abstract = (
                        reconstruct_abstract(
                            paper.get(
                                "abstract_inverted_index"
                            )
                        )
                    )

                    text = (
                        f"{title} {abstract}"
                        .lower()
                    )

                    primary_found = (
                        primary.lower()
                        in text
                    )

                    secondary_found = (
                        secondary.lower()
                        in text
                    )

                    if not (
                        primary_found
                        and secondary_found
                    ):
                        continue

                    paper_id = (
                        paper.get("id")
                    )

                    if not paper_id:
                        continue

                    all_results[
                        paper_id
                    ] = paper

                    valid_ids.add(
                        paper_id
                    )

                # --------------------------------------
                # Pagination
                # --------------------------------------

                next_cursor = (
                    data
                    .get("meta", {})
                    .get("next_cursor")
                )

                if not next_cursor:
                    break

                cursor = next_cursor

            print(
                f"    Valid papers: "
                f"{len(valid_ids)}"
            )

    print(
        f"  Unique topic papers: "
        f"{len(all_results)}"
    )

    return list(
        all_results.values()
    )