import requests

from datetime import date, timedelta


BIORXIV_BASE_URL = "https://api.biorxiv.org/details/biorxiv"


def fetch_biorxiv_papers(days=2):
    """
    Fetch all bioRxiv papers published within
    the last X days.

    Returns raw bioRxiv API records.
    """

    start_date = date.today() - timedelta(days=days)
    end_date = date.today()

    cursor = 0
    all_papers = []

    while True:

        url = (
            f"{BIORXIV_BASE_URL}/"
            f"{start_date}/"
            f"{end_date}/"
            f"{cursor}"
        )

        try:

            response = requests.get(
                url,
                timeout=60
            )

            response.raise_for_status()

        except requests.exceptions.RequestException as error:

            print(
                f"bioRxiv request failed: {error}"
            )

            break

        data = response.json()

        papers = data.get(
            "collection",
            []
        )

        if not papers:
            break

        all_papers.extend(papers)

        print(
            f"  bioRxiv: retrieved "
            f"{len(all_papers)} papers"
        )

        # bioRxiv returns 30 records per page
        if len(papers) < 30:
            break

        cursor += 30

    print(
        f"Total bioRxiv papers retrieved: "
        f"{len(all_papers)}"
    )

    return all_papers