import requests


def fetch_abstract_by_doi(doi):
    if not doi:
        return None

    # OpenAlex stores DOI as a full URL
    doi = doi.replace("https://doi.org/", "")

    url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"

    params = {
        "query": f'DOI:"{doi}"',
        "format": "json",
        "resultType": "core",
        "pageSize": 1,
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=30
        )

        response.raise_for_status()
        data = response.json()

        results = data.get("resultList", {}).get("result", [])

        if not results:
            return None

        return results[0].get("abstractText")

    except requests.exceptions.RequestException as error:
        print(f"Europe PMC request failed: {error}")
        return None