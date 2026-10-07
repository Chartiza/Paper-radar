import argparse
import yaml
import pandas as pd
import os

from src.biorxiv import fetch_biorxiv_papers
from src.telegram import send_paper_radar_report

from src.normalize import (
    normalize_openalex_paper,
    normalize_biorxiv_paper,
)
from src.openalex import (
    fetch_journal_papers,
    fetch_author_papers,
    fetch_topic_papers,
)
from src.deduplicate import deduplicate_by_doi
from src.filters import match_topics
from src.europe_pmc import fetch_abstract_by_doi
from src.report import generate_markdown_report
from src.weather import fetch_weather

# --------------------------------------------------
# Read config.yaml
# --------------------------------------------------

with open("config.yaml", "r") as file:
    config = yaml.safe_load(file)


# --------------------------------------------------
# Command-line arguments
# --------------------------------------------------

parser = argparse.ArgumentParser(description="Paper Radar")

parser.add_argument(
    "--days",
    type=int,
    default=None,
    help="Number of days to look back for papers"
)

args = parser.parse_args()


# --------------------------------------------------
# Determine lookback period
# --------------------------------------------------

if args.days is not None:
    lookback_days = args.days
else:
    lookback_days = config["lookback_days"]

print(f"Lookback period: {lookback_days} days")


# --------------------------------------------------
# Fetch papers from selected journals
# --------------------------------------------------

journal_papers = []

for journal in config["journals"]:

    journal_name = journal["name"]
    source_id = journal["openalex_id"]

    print(f"\nSearching papers from: {journal_name}")

    raw_results = fetch_journal_papers(
        source_id=source_id,
        days=lookback_days
    )

    normalized_results = []

    for paper in raw_results:
        normalized = normalize_openalex_paper(paper)

        normalized["match_journal"] = True
        normalized["matched_journal"] = journal_name

        normalized["match_author"] = False
        normalized["matched_author"] = None

        normalized_results.append(normalized)

    journal_papers.extend(normalized_results)

    print(
        f"Found {len(normalized_results)} papers "
        f"from {journal_name}"
    )


# --------------------------------------------------
# Fetch papers from followed authors
# --------------------------------------------------

author_papers = []

for author in config["authors"]:

    author_name = author["name"]
    author_id = author["openalex_id"]

    print(f"\nSearching papers from author: {author_name}")

    raw_results = fetch_author_papers(
        author_id=author_id,
        days=lookback_days
    )

    normalized_results = []

    for paper in raw_results:
        normalized = normalize_openalex_paper(paper)

        normalized["match_author"] = True
        normalized["matched_author"] = author_name

        normalized["match_journal"] = False
        normalized["matched_journal"] = None

        normalized_results.append(normalized)

    author_papers.extend(normalized_results)

    print(
        f"Found {len(normalized_results)} papers "
        f"from {author_name}"
    )

# --------------------------------------------------
# Fetch papers by topics
# --------------------------------------------------

topic_papers = []

for topic_name, topic_info in config["topics"].items():

    primary_keywords = topic_info.get(
        "primary_keywords",
        []
    )

    secondary_keywords = topic_info.get(
        "secondary_keywords",
        []
    )

    print(
        f"\nSearching papers for topic: {topic_name}"
    )

    raw_results = fetch_topic_papers(
        primary_keywords=primary_keywords,
        secondary_keywords=secondary_keywords,
        days=lookback_days
    )

    normalized_results = []

    for paper in raw_results:

        normalized = normalize_openalex_paper(paper)

        # These papers have already passed
        # primary + secondary retrieval
        normalized["match_topic"] = True

        normalized["match_journal"] = False
        normalized["matched_journal"] = None

        normalized["match_author"] = False
        normalized["matched_author"] = None

        normalized_results.append(normalized)

    topic_papers.extend(normalized_results)

    print(
        f"Found {len(normalized_results)} papers "
        f"for topic {topic_name}"
    )


# --------------------------------------------------
# bioRxiv topic papers
# --------------------------------------------------

biorxiv_papers = []

biorxiv_config = config.get(
    "biorxiv",
    {}
)

if biorxiv_config.get(
    "enabled",
    True
):

    print("\nSearching bioRxiv...")

    raw_biorxiv = fetch_biorxiv_papers(
        days=lookback_days
    )

    for paper in raw_biorxiv:

        normalized = normalize_biorxiv_paper(
            paper
        )

        topic_matches = match_topics(
            title=normalized.get("title"),
            abstract=normalized.get("abstract"),
            topics_config=config["topics"]
        )

        # Keep only papers matching our
        # primary + secondary topic logic
        if not topic_matches:
            continue

        normalized[
            "topic_matches"
        ] = topic_matches

        normalized[
            "match_topic"
        ] = True

        biorxiv_papers.append(
            normalized
        )

    print(
        f"bioRxiv topic matches: "
        f"{len(biorxiv_papers)}"
    )

else:

    print(
        "\nbioRxiv search disabled in config.yaml"
    )
# --------------------------------------------------
# Merge journal and author papers
# --------------------------------------------------

all_papers = (
    journal_papers
    + author_papers
    + topic_papers
    + biorxiv_papers
)

print(
    f"\nTotal papers before deduplication: "
    f"{len(all_papers)}"
)


# --------------------------------------------------
# Deduplicate papers
# --------------------------------------------------

unique_papers = deduplicate_by_doi(all_papers)

print(
    f"Total papers after deduplication: "
    f"{len(unique_papers)}"
)

# --------------------------------------------------
# Fill missing abstracts using Europe PMC
# --------------------------------------------------

missing_abstracts = 0
abstracts_added = 0

for paper in unique_papers:

    if not paper.get("abstract"):
        missing_abstracts += 1

        abstract = fetch_abstract_by_doi(
            paper.get("doi")
        )

        if abstract:
            paper["abstract"] = abstract
            abstracts_added += 1


print(
    f"\nMissing OpenAlex abstracts: {missing_abstracts}"
)

print(
    f"Abstracts added from Europe PMC: {abstracts_added}"
)

# --------------------------------------------------
# Match topics in real papers
# --------------------------------------------------

for paper in unique_papers:

    topic_matches = match_topics(
        title=paper.get("title"),
        abstract=paper.get("abstract"),
        topics_config=config["topics"]
    )

    paper["topic_matches"] = topic_matches

    if topic_matches:
        paper["match_topic"] = True
    else:
        paper["match_topic"] = False


# --------------------------------------------------
# Add selection reason
# --------------------------------------------------

for paper in unique_papers:

    reasons = []

    if paper.get("match_journal"):
        reasons.append("selected_journal")

    if paper.get("match_author"):
        reasons.append("followed_author")

    if paper.get("match_topic"):
        reasons.append("topic")

    paper["selection_reason"] = reasons
    paper["selection_reason_text"] = " + ".join(reasons)

# --------------------------------------------------
# Save results to CSV
# --------------------------------------------------

os.makedirs(
    "output",
    exist_ok=True
)

df = pd.DataFrame(unique_papers)

csv_output = config.get(
    "output",
    {}
).get(
    "csv",
    "output/papers.csv"
)
df.to_csv(
    csv_output,
    index=False
)

print(
    f"\nSaved {len(unique_papers)} unique papers "
    "to output/papers.csv"
)

# --------------------------------------------------
# Weather
# --------------------------------------------------
weather = None

weather_config = config.get("weather", {})

if weather_config.get("enabled", False):
    weather = fetch_weather(
        latitude=weather_config["latitude"],
        longitude=weather_config["longitude"],
        timezone=weather_config.get(
            "timezone",
            "auto"
        )
    )

# --------------------------------------------------
# Generate Markdown report
# --------------------------------------------------

report = generate_markdown_report(
    papers=unique_papers,
    lookback_days=lookback_days,
    weather=weather,
    location=weather_config.get("location")
)

markdown_output = config.get(
    "output",
    {}
).get(
    "markdown",
    "output/latest_papers.md"
)

with open(
    markdown_output,
    "w",
    encoding="utf-8"
) as file:
    file.write(report)

print(
    "Saved Markdown report to "
    f"{markdown_output}"
)

# ==================================================
# Run summary
# ==================================================

journal_count = sum(
    bool(paper.get("match_journal"))
    for paper in unique_papers
)

author_count = sum(
    bool(paper.get("match_author"))
    for paper in unique_papers
)

topic_count = sum(
    bool(paper.get("match_topic"))
    for paper in unique_papers
)

biorxiv_count = sum(
    paper.get("source") == "biorxiv"
    for paper in unique_papers
)

print()
print("=" * 45)
print("Paper Radar complete")
print("=" * 45)

print(
    f"Lookback period:       {lookback_days} days"
)

print(
    f"Selected journal:      {journal_count}"
)

print(
    f"Followed author:       {author_count}"
)

print(
    f"Topic matches:         {topic_count}"
)

print(
    f"Direct bioRxiv:        {biorxiv_count}"
)

print(
    f"Final unique papers:   {len(unique_papers)}"
)

print()
print("Saved:")
print("  output/papers.csv")
print("  output/latest_papers.md")

print("=" * 45)

# ==================================================
# Send Telegram report
# ==================================================

try:

    send_paper_radar_report(
        unique_papers
    )

    print(
        "Telegram report sent successfully."
    )

except Exception as error:

    print(
        f"Telegram report failed: {error}"
    )