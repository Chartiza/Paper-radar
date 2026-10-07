import argparse
import ast
from datetime import date, timedelta

import pandas as pd
import yaml

from src.report import generate_markdown_report
from src.weather import fetch_weather


# ==================================================
# Command-line arguments
# ==================================================

parser = argparse.ArgumentParser(
    description=(
        "Generate Paper Radar Markdown report "
        "from an existing papers.csv file."
    )
)

parser.add_argument(
    "--days",
    type=int,
    default=None,
    help=(
        "Keep papers published within the last "
        "X days. If omitted, use lookback_days "
        "from config.yaml."
    )
)

parser.add_argument(
    "--input",
    default="output/papers.csv",
    help="Input CSV file."
)

parser.add_argument(
    "--output",
    default="output/latest_papers.md",
    help="Output Markdown file."
)

args = parser.parse_args()


# ==================================================
# Read config
# ==================================================

with open(
    "config.yaml",
    "r",
    encoding="utf-8"
) as file:

    config = yaml.safe_load(file)


# ==================================================
# Determine lookback period
# ==================================================

if args.days is not None:
    lookback_days = args.days
else:
    lookback_days = config.get(
        "lookback_days",
        2
    )


# ==================================================
# Read existing CSV
# ==================================================

df = pd.read_csv(
    args.input
)

print(
    f"Loaded {len(df)} papers "
    f"from {args.input}"
)


# ==================================================
# Restore lists / dictionaries stored in CSV
# ==================================================

def parse_object(value):
    """
    Convert string representations of lists
    and dictionaries back to Python objects.
    """

    if pd.isna(value):
        return None

    if not isinstance(value, str):
        return value

    try:
        return ast.literal_eval(value)

    except (ValueError, SyntaxError):
        return value


object_columns = [
    "authors",
    "topic_matches",
    "selection_reason",
]

for column in object_columns:

    if column in df.columns:

        df[column] = df[
            column
        ].apply(
            parse_object
        )


# ==================================================
# Filter by publication date
# ==================================================

if "publication_date" in df.columns:

    df["publication_date"] = pd.to_datetime(
        df["publication_date"],
        errors="coerce"
    )

    start_date = (
        date.today()
        - timedelta(
            days=lookback_days
        )
    )

    start_timestamp = pd.Timestamp(
        start_date
    )

    df = df[
        df["publication_date"]
        >= start_timestamp
    ].copy()

    # Convert dates back to YYYY-MM-DD strings
    # for the Markdown report
    df["publication_date"] = (
        df["publication_date"]
        .dt.strftime("%Y-%m-%d")
    )


print(
    f"{len(df)} papers remain "
    f"within the last {lookback_days} days"
)


# ==================================================
# Convert NaN values to None
# ==================================================

df = df.astype(object).where(
    pd.notnull(df),
    None
)


# ==================================================
# Convert DataFrame to paper dictionaries
# ==================================================

papers = df.to_dict(
    orient="records"
)


# ==================================================
# Weather
# ==================================================

weather = None

weather_config = config.get(
    "weather",
    {}
)

if weather_config.get(
    "enabled",
    False
):

    weather = fetch_weather(
        latitude=weather_config[
            "latitude"
        ],
        longitude=weather_config[
            "longitude"
        ],
        timezone=weather_config.get(
            "timezone",
            "auto"
        )
    )


# ==================================================
# Generate Markdown report
# ==================================================

report = generate_markdown_report(
    papers=papers,
    lookback_days=lookback_days,
    weather=weather,
    location=weather_config.get(
        "location"
    )
)


# ==================================================
# Save report
# ==================================================

with open(
    args.output,
    "w",
    encoding="utf-8"
) as file:

    file.write(report)


# ==================================================
# Summary
# ==================================================

print()
print("Paper Radar report generated")
print("----------------------------")
print(
    f"Lookback: {lookback_days} days"
)
print(
    f"Papers:   {len(papers)}"
)
print(
    f"Saved:    {args.output}"
)