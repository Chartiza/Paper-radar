# Paper Radar v1

conda activate paper-radar
python run.py --days 3
export OPENALEX_API_KEY="sqtWKdP72UbW0zGZ4rpumh"
echo $OPENALEX_API_KEY

## Overview

**Paper Radar** is a lightweight research-paper monitoring tool designed to retrieve, filter, deduplicate, and summarize newly published scientific literature relevant to a researcher’s interests.

The program runs locally in Python and creates a compact morning research report containing:

- papers from selected journals;
- papers from followed authors;
- papers matching configured research topics;
- relevant recent bioRxiv preprints;
- publication dates and sources;
- links to the original publications;
- a short explanation of why each paper was selected;
- optional local weather information.

The program produces both a machine-readable CSV file and a human-readable Markdown report.

---

# 1. Main workflow

Paper Radar combines several independent literature-discovery routes:

1. **Selected journals**
2. **Followed authors**
3. **Research-topic searches**
4. **Direct bioRxiv search**

The results are normalized into a common format, merged, deduplicated, enriched when possible, and written to the final outputs.

Conceptually:

```text
OpenAlex
├── selected journals
├── followed authors
└── topic searches
          ↓
       normalize

bioRxiv API
└── recent preprints
          ↓
       normalize
          ↓
       topic filter

          ↓
       merge
          ↓
     deduplicate
          ↓
Europe PMC abstract enrichment
          ↓
     papers.csv
          ↓
   Markdown report
```

---

# 2. Project structure

```text
paper_radar/
│
├── config.yaml
├── run.py
├── generate_report.py
├── requirements.txt
│
├── src/
│   ├── __init__.py
│   ├── openalex.py
│   ├── biorxiv.py
│   ├── normalize.py
│   ├── filters.py
│   ├── deduplicate.py
│   ├── europe_pmc.py
│   ├── weather.py
│   └── report.py
│
└── output/
    ├── papers.csv
    └── latest_papers.md
```

---

# 3. Requirements

Recommended Python version:

```text
Python 3.11
```

Core Python packages used by the current version include:

```text
requests
pandas
PyYAML
```

A dedicated conda environment can be created with:

```bash
conda create -n paper-radar python=3.11
conda activate paper-radar
```

Install required packages:

```bash
pip install requests pandas pyyaml
```

---

# 4. Configuration

Most Paper Radar behaviour is controlled through:

```text
config.yaml
```

Example configuration:

```yaml
lookback_days: 2


# ==================================================
# Selected journals
# ==================================================

journals:

  - name: Nature Microbiology
    openalex_id: S2764926557

  - name: Nature Reviews Microbiology
    openalex_id: S56802129


# ==================================================
# Followed authors
# ==================================================

authors:

  - name: Rob Finn
    openalex_id: A5104045098


# ==================================================
# Research topics
# ==================================================

topics:

  microbiome:

    primary_keywords:
      - microbiome
      - microbiota
      - metagenomics

    secondary_keywords:
      - community dynamics
      - community assembly
      - ecological dynamics
      - RFN20
      - niche occupation
      - niche monopolization


  archaea:

    primary_keywords:
      - archaea
      - archaeal
      - methanogen
      - methanogenesis
      - Methanobrevibacter

    secondary_keywords:
      - prevalence
      - abundance
      - population
      - age
      - human gut


# ==================================================
# bioRxiv
# ==================================================

biorxiv:
  enabled: true


# ==================================================
# Weather
# ==================================================

weather:
  enabled: true
  location: Tartu
  latitude: 58.3776
  longitude: 26.7290
  timezone: Europe/Tallinn


# ==================================================
# Output
# ==================================================

output:
  csv: output/papers.csv
  markdown: output/latest_papers.md
```

---

# 5. Lookback period

The default search period is defined in:

```yaml
lookback_days: 2
```

It can be overridden from the command line:

```bash
python run.py --days 7
```

This searches publications from the last seven days.

Examples:

```bash
python run.py --days 2
python run.py --days 7
python run.py --days 30
```

---

# 6. Selected journals

Every recent publication from a configured journal is included regardless of topic.

Example:

```yaml
journals:

  - name: Nature Microbiology
    openalex_id: S2764926557
```

Journal retrieval is performed through the OpenAlex API using the OpenAlex source ID.

A paper from a selected journal receives:

```text
match_journal = True
```

and the journal name is retained as the reason for inclusion.

---

# 7. Followed authors

All recent publications from configured authors are included, independent of journal or research topic.

Example:

```yaml
authors:

  - name: Rob Finn
    openalex_id: A5104045098
```

A matching paper receives:

```text
match_author = True
```

The followed author is recorded in:

```text
matched_author
```

---

# 8. Topic matching

Topic selection uses a two-layer keyword model.

A paper is considered a valid topic match only when it contains:

```text
at least one PRIMARY keyword
AND
at least one SECONDARY keyword
```

For example:

```yaml
microbiome:

  primary_keywords:
    - microbiome
    - microbiota
    - metagenomics

  secondary_keywords:
    - community dynamics
    - ecological dynamics
    - RFN20
```

A valid paper could contain:

```text
microbiome
+
community dynamics
```

or:

```text
metagenomics
+
RFN20
```

A paper containing only:

```text
microbiome
```

is not sufficient.

The matching is checked against:

```text
title + abstract
```

The output records which terms caused the match.

Example:

```text
Topic: microbiome → community dynamics
```

---

# 9. OpenAlex topic retrieval

To reduce ranking bias from broad searches, Paper Radar searches each:

```text
primary keyword × secondary keyword
```

combination independently.

For example:

```text
"microbiome" + "community dynamics"
"microbiome" + "RFN20"
"metagenomics" + "community dynamics"
...
```

Returned papers are then locally verified to ensure that both terms actually occur in the title or abstract.

Results are merged using the OpenAlex work ID.

---

# 10. Direct bioRxiv integration

Paper Radar also queries the bioRxiv API directly.

This is useful because newly posted preprints can be identified independently of OpenAlex indexing.

The bioRxiv workflow is:

```text
retrieve recent bioRxiv papers
        ↓
normalize metadata
        ↓
apply Paper Radar topic logic
        ↓
retain only valid topic matches
        ↓
merge with OpenAlex papers
```

bioRxiv retrieval can be disabled in `config.yaml`:

```yaml
biorxiv:
  enabled: false
```

When enabled:

```yaml
biorxiv:
  enabled: true
```

Only preprints satisfying the configured primary + secondary topic logic are added.

---

# 11. Metadata normalization

Papers from different sources are converted to a common structure.

Typical fields include:

```text
title
authors
journal
publication_date
doi
url
abstract
source
match_journal
matched_journal
match_author
matched_author
match_topic
topic_matches
selection_reason
```

This allows OpenAlex and bioRxiv records to be handled by the same downstream code.

---

# 12. Deduplication

The same paper may be discovered through multiple routes.

For example, one publication may simultaneously be:

```text
from Nature Microbiology
+
a topic match
+
written by a followed author
```

Paper Radar keeps only one copy while preserving all match information.

DOIs are normalized before deduplication.

Version suffixes such as:

```text
.v1
.v2
```

are removed during DOI comparison.

For records without a DOI, a fallback key based on:

```text
normalized title + first author
```

is used.

The deduplicated record retains all relevant reasons for inclusion.

---

# 13. Thesis and repository records

Paper Radar does not automatically exclude theses or repository publications.

This is intentional.

For example, a relevant thesis can remain in the report if it satisfies the configured research-topic logic.

Repository or institution names may appear as the publication source.

Future versions may explicitly label such records as:

```text
Thesis · University of Pretoria
```

or similar.

---

# 14. Abstract enrichment

Some OpenAlex records do not contain an abstract.

For papers with a DOI but no abstract, Paper Radar queries Europe PMC.

Europe PMC is used only as an enrichment source, not as the main literature discovery system.

The request uses:

```text
resultType = core
```

so that available abstract text is returned.

If Europe PMC cannot provide an abstract, the record is retained without one.

---

# 15. CSV output

The primary data output is:

```text
output/papers.csv
```

The CSV contains the normalized and deduplicated paper records.

This file can be:

- inspected manually;
- used for downstream analysis;
- edited manually;
- reused to regenerate a Markdown report without running literature searches again.

---

# 16. Markdown report

The human-readable report is saved as:

```text
output/latest_papers.md
```

The report is designed as a compact morning research briefing.

Example structure:

```text
Good morning, Researcher! ☀️

Sunday, 04 October 2026

Weather information

Your Paper Radar searched the last 2 days
and found X papers worth checking.

Today's mix:
X followed-author papers
X topic matches
X selected-journal papers
```

The report then contains two separate tables.

---

# 17. Papers selected for you

The first table contains the highest-priority papers:

```text
topic matches
+
followed-author papers
```

Columns:

```text
Date
Paper title
Published at
Reason to include
Link
```

Example:

```text
2026-10-04
Ecological stability masks rapid evolution...
bioRxiv
Topic: microbiome → ecological dynamics
Open paper
```

For published articles, `Published at` contains the journal name.

For direct bioRxiv records:

```text
bioRxiv
```

is displayed.

If a priority paper also belongs to a selected journal, it remains in this first table and is not repeated in the journal table.

---

# 18. Selected journals table

The second table contains papers retrieved solely because they were published in a configured journal.

Columns:

```text
Date
Paper title
Journal
Link
```

This allows rapid scanning of journals of interest without mixing them with personally targeted topic matches.

---

# 19. Weather information

Paper Radar can optionally include current weather information in the morning report.

Example:

```text
Tartu: 12°C · Partly cloudy · feels like 10°C · 20% rain · today's high 14°C
```

Weather settings are configured in:

```yaml
weather:
  enabled: true
  location: Tartu
  latitude: 58.3776
  longitude: 26.7290
  timezone: Europe/Tallinn
```

Weather can be disabled using:

```yaml
weather:
  enabled: false
```

Failure of the weather API does not prevent generation of the research report.

---

# 20. Running Paper Radar

The main command is:

```bash
python run.py
```

This uses the default period from:

```yaml
lookback_days
```

To override it:

```bash
python run.py --days 5
```

The full run performs:

```text
journal retrieval
author retrieval
topic retrieval
bioRxiv retrieval
normalization
deduplication
abstract enrichment
CSV generation
Markdown generation
```

---

# 21. Regenerating a report from an existing CSV

Paper Radar can generate a Markdown report without performing new literature searches.

Use:

```bash
python generate_report.py
```

This reads:

```text
output/papers.csv
```

and creates:

```text
output/latest_papers.md
```

A custom lookback period can also be applied:

```bash
python generate_report.py --days 5
```

In this case, the existing CSV is filtered by publication date before report generation.

---

# 22. Custom report input and output files

A different CSV can be supplied:

```bash
python generate_report.py \
    --input output/papers.csv
```

A custom Markdown output file can also be created:

```bash
python generate_report.py \
    --days 30 \
    --output output/monthly_report.md
```

This makes it possible to create multiple reports from the same underlying dataset.

---

# 23. Terminal summary

At the end of a successful run, Paper Radar prints a concise summary.

Example:

```text
=============================================
Paper Radar complete
=============================================
Lookback period:       5 days
Selected journal:      19
Followed author:       1
Topic matches:         7
Direct bioRxiv:        2
Final unique papers:   24

Saved:
  output/papers.csv
  output/latest_papers.md
=============================================
```

The categories can overlap.

For example, a topic-matching paper may also come from a selected journal.

Therefore:

```text
Final unique papers
```

is the final deduplicated paper count.

---

# 24. Current data sources

## OpenAlex

Used for:

- selected journal retrieval;
- followed-author retrieval;
- research-topic searching;
- publication metadata.

## bioRxiv

Used for:

- direct retrieval of recent preprints;
- early detection of relevant manuscripts.

## Europe PMC

Used for:

- filling missing abstracts when a DOI is available.

## Weather API

Used only for:

- optional weather information in the Markdown morning briefing.

---

# 25. Error handling

The program is designed so that failure of one external service does not necessarily stop the entire run.

Examples:

- if Europe PMC cannot find an abstract, the paper remains;
- if weather retrieval fails, the report is still generated;
- bioRxiv can be disabled independently;
- duplicate papers are merged rather than discarded blindly.

OpenAlex request-limit handling remains an area for future improvement.

Because the current intended use is approximately one run per day, the existing request volume is currently considered acceptable.

---

# 26. Current limitations

Version 1 intentionally remains lightweight.

Known limitations include:

- OpenAlex rate-limit handling is basic;
- Crossref fallback is not implemented;
- publication types are not yet standardized;
- thesis/repository records are not explicitly classified;
- no persistent paper-history database is maintained;
- previously seen papers are not automatically remembered between independent runs;
- no machine-learning or AI relevance scoring is used;
- Telegram/email delivery is not yet implemented.

---

# 27. Design philosophy

Paper Radar v1 intentionally avoids building a large recommendation system.

Instead, selection rules remain explicit and interpretable.

Every paper should have a clear reason for appearing:

```text
followed author
selected journal
topic match
```

Topic selection is based on transparent keyword combinations rather than opaque ranking.

This keeps the program easy to inspect, modify, and validate.

---

# 28. Planned future development

The main future automation plan is:

```text
Paper Radar
    ↓
GitHub repository
    ↓
GitHub Actions scheduled run
    ↓
daily report generation
    ↓
Telegram delivery
```

The intended workflow is eventually to run Paper Radar automatically once per day without requiring the local computer to be active.

A Telegram bot could send a compact summary such as:

```text
Good morning, Researcher! ☀️

3 priority papers today
12 papers from selected journals

Full Paper Radar report attached.
```

Potential future improvements include:

- GitHub Actions scheduling;
- Telegram bot delivery;
- weekly digests;
- persistent paper history;
- Crossref metadata fallback;
- explicit publication-type classification;
- filtering corrections/editorials;
- configurable priority levels;
- read-later workflows;
- more advanced relevance ranking.

---

# 29. Version status

**Paper Radar v1 — local version**

Current status:

```text
✓ OpenAlex journal retrieval
✓ OpenAlex author retrieval
✓ two-layer research-topic matching
✓ direct bioRxiv integration
✓ DOI/title-based deduplication
✓ Europe PMC abstract enrichment
✓ CSV output
✓ Markdown morning report
✓ separate priority and journal tables
✓ weather information
✓ configurable lookback period
✓ report regeneration from existing CSV
✓ terminal run summary
✓ config-driven journal, author, topic and bioRxiv settings
```

The local v1 is considered complete.

The next major development phase is optional automation using:

```text
GitHub Actions + Telegram
```