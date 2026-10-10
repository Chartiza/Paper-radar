import argparse
import pandas as pd

from src.author_lookup import (
    get_author_candidates,
    get_author_papers,
    safe_filename,
)


# ==================================================
# Choose author
# ==================================================

def choose_author(candidates):

    if not candidates:
        print("No authors found.")
        return None

    print()
    print("Possible authors:")
    print()

    for i, author in enumerate(
        candidates,
        start=1
    ):

        affiliations = author.get(
            "affiliations",
            []
        )

        affiliations_text = (
            ", ".join(affiliations)
            if affiliations
            else "Unknown affiliation"
        )

        print(
            f"[{i}] {author['name']}"
        )

        print(
            f"    OpenAlex ID: "
            f"{author['openalex_id']}"
        )

        print(
            f"    Affiliation: "
            f"{affiliations_text}"
        )

        if author.get("orcid"):

            print(
                f"    ORCID: "
                f"{author['orcid']}"
            )

        print(
            f"    Works: "
            f"{author['works_count']}"
        )

        print(
            f"    Citations: "
            f"{author['cited_by_count']}"
        )

        print()

    while True:

        choice = input(
            "Choose the correct author "
            "(number or q): "
        ).strip()

        if choice.lower() == "q":
            return None

        try:
            choice = int(choice)

        except ValueError:

            print(
                "Please enter a number."
            )

            continue

        if 1 <= choice <= len(candidates):

            return candidates[
                choice - 1
            ]

        print(
            "Invalid selection."
        )


# ==================================================
# Command line
# ==================================================

parser = argparse.ArgumentParser(
    description=(
        "Search OpenAlex for an author and "
        "retrieve their recent papers."
    )
)

parser.add_argument(
    "--name",
    required=True,
    help="Author name"
)

parser.add_argument(
    "--days",
    type=int,
    default=183,
    help=(
        "Lookback period in days "
        "(default: 183 ≈ 6 months)"
    )
)

args = parser.parse_args()


# ==================================================
# Search author candidates
# ==================================================

print()
print(
    f'Searching OpenAlex for: '
    f'"{args.name}"'
)

candidates = get_author_candidates(
    args.name
)

selected_author = choose_author(
    candidates
)

if selected_author is None:

    print(
        "No author selected."
    )

    raise SystemExit


# ==================================================
# Fetch papers
# ==================================================

author_name = selected_author[
    "name"
]

author_id = selected_author[
    "openalex_id"
]

print()
print(
    f"Selected: {author_name}"
)

print(
    f"OpenAlex ID: {author_id}"
)

print()
print(
    f"Searching papers from "
    f"the last {args.days} days..."
)

papers = get_author_papers(
    author_id=author_id,
    days=args.days
)


# ==================================================
# Save CSV
# ==================================================

filename = (
    f"output/"
    f"{safe_filename(author_name)}"
    f"_papers.csv"
)

df = pd.DataFrame(
    papers
)

df.to_csv(
    filename,
    index=False
)


# ==================================================
# Print results
# ==================================================

print()
print(
    f"Found {len(papers)} papers"
)

print(
    f"Saved to: {filename}"
)

print()

for paper in papers:

    publication_date = (
        paper.get("publication_date")
        or ""
    )

    title = (
        paper.get("title")
        or "Untitled"
    )

    journal = (
        paper.get("journal")
        or ""
    )

    link = (
        paper.get("doi")
        or paper.get("url")
        or ""
    )

    print(
        f"{publication_date} | {title}"
    )

    if journal:

        print(
            f"  {journal}"
        )

    if link:

        print(
            f"  {link}"
        )

    print()