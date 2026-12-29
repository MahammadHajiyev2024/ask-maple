# Ask Maple

[![CI](https://github.com/MahammadHajiyev2024/ask-maple/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/MahammadHajiyev2024/ask-maple/actions/workflows/ci.yml)

Ask a company's sales data a question in plain English, and see exactly how the answer was
calculated.

> **Status:** Phase 1 (data and metrics) is in progress. There's no working app yet.

## Overview

Ask Maple will be a public web app for asking questions about Maple Home & Gift Ltd, a UK-based
online wholesaler of home decor and giftware. The data comes from the gold layer of my
[ERP analytics pipeline](https://github.com/MahammadHajiyev2024/erp-analytics-pipeline), which
builds it from an ERP system with Databricks and dbt.

AI-written SQL can be wrong and still look right. Ask Maple is designed around that problem:

- **Approved metrics first.** The AI picks from KPIs defined and tested in dbt, and code writes
  the SQL. If no KPI fits, the AI writes its own read-only SQL and the answer is labelled
  exploratory.
- **Every answer shows its work,** including the SQL, the KPI definition, and whether the data
  behind it is real or simulated.
- **Accuracy is measured and published,** using a fixed set of test questions with known answers.

## Architecture

This is the planned design.

```mermaid
flowchart TB
    gold["Gold tables in Databricks"] -->|export script| snapshot["Snapshot<br/>Parquet files and control totals"]
    snapshot --> dbt["dbt on DuckDB<br/>Clean views, tests, metric definitions"]
    dbt --> tools["Three tools<br/>Approved metrics, catalog search, read-only SQL"]
    tools <--> claude["Claude<br/>Chooses which tool to use"]
    claude <--> api["FastAPI"]
    api <--> page["Web page"]
```

The snapshot is the only link between the two projects. An export script copies the gold tables to
Parquet files, along with control totals calculated separately in Databricks. Tests fail if the
metrics here don't match those totals.

The public app never queries Databricks, so visitors can't use up the pipeline's compute quota. The
cost is that answers are only as recent as the last export. The app treats the last sale date in the
snapshot as today, and the page will always show it.

## Roadmap

- [ ] Phase 1: Data snapshot and metric definitions
- [ ] Phase 2: Query engine, SQL safety, and vector search
- [ ] Phase 3: AI question answering and evaluation
- [ ] Phase 4: Web interface
- [ ] Phase 5: Public launch

## Development

You need [Git](https://git-scm.com/) and [uv](https://docs.astral.sh/uv/), which installs the right
Python version for you.

```bash
git clone https://github.com/MahammadHajiyev2024/ask-maple.git
cd ask-maple
uv sync
uv run pre-commit install
```

Run the same checks as CI with these commands.

```bash
uv run ruff check --fix .
uv run ruff format .
uv run sqlfluff lint export
uv run pytest
```

### Making a New Snapshot

This needs access to the pipeline's Databricks workspace. Copy `.env.example` to `.env`, fill in the
settings, and run the export while the pipeline is idle.

```bash
uv run --env-file .env python -m export.gold
```

The files go to `data/snapshot/`, which Git ignores. `manifest.json` is written last, so it only
exists if every table and control total was exported.

## Data

Sales history comes from [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
(CC BY 4.0), with dates shifted forward. Exchange rates come from
[FRED](https://fred.stlouisfed.org/), Federal Reserve Bank of St. Louis. Maple Home & Gift is
fictional. Costs, stock, and payments are simulated, as is all activity after the historical period.

## License

The code is released under the [MIT License](LICENSE). The UCI Online Retail II data keeps its own
CC BY 4.0 license.
