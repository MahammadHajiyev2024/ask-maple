# Ask Maple

Ask a company's sales data a question in plain English, and see exactly how the answer was
calculated.

> **Status:** Just started. Phase 1 (data and metrics) is next.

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

## Roadmap

- [ ] Phase 1: Data snapshot and metric definitions
- [ ] Phase 2: Query engine, SQL safety, and vector search
- [ ] Phase 3: AI question answering and evaluation
- [ ] Phase 4: Web interface
- [ ] Phase 5: Public launch

## Data

Sales history comes from [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
(CC BY 4.0), with dates shifted forward. Exchange rates come from
[FRED](https://fred.stlouisfed.org/), Federal Reserve Bank of St. Louis. Maple Home & Gift is
fictional. Costs, stock, and payments are simulated, as is all activity after the historical period.

## License

The code is released under the [MIT License](LICENSE). The UCI Online Retail II data keeps its own
CC BY 4.0 license.
