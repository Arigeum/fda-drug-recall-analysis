# FDA Drug Recall & Enforcement Trend Analysis (SQL & Python)

An end-to-end healthcare data analytics project auditing **18,237 FDA drug enforcement records** (2006-02-24 to 2026-12-03) from the openFDA Drug Enforcement database to evaluate clinical recall root causes, hazard severity, and regulatory reporting lag.

## Project Workflow
1. **Data Ingestion (`load_data.py`):** Parsed nested openFDA bulk JSON data and flattened National Drug Code (NDC), generic/brand names, and enforcement metadata into a local SQLite database (`fda_recalls.db`).
2. **SQL Data Cleaning & Feature Engineering (`clean_recalls.sql`):**
   - Deduplicated recall records and standardized manufacturer naming conventions (`recalling_firm_clean`).
   - Converted raw `YYYYMMDD` strings into ISO dates (`YYYY-MM-DD`) and computed **regulatory reporting lag** (days between manufacturer recall initiation and FDA enforcement report publication).
   - Flagged records with valid indexed NDCs (`has_ndc`) to separate commercial products from unindexed/compounded drugs.
   - Engineered clinical root-cause categories (`recall_category`) using pattern matching on free-text recall reasons.
3. **Statistical Analysis & Visualization (`analyze_recalls.py`):** Queried the cleaned SQL view into Pandas and generated high-resolution visualizations using Matplotlib.

## Key Findings
- **Dataset Scope:** Analyzed **18,237** validated recall records; **17.9%** contained indexed National Drug Codes (NDCs).
- **Hazard Severity Breakdown:** **1,766 Class I** (life-threatening/serious adverse health consequences), **14,743 Class II** (temporary/reversible health consequences), and **1,726 Class III** (unlikely to cause adverse health consequences).
- **Primary Clinical Driver:** **Contamination / Sterility** accounted for the largest share of enforcement actions (**9,099 recalls**).
- **Regulatory Lag:** Across all enforcement events, the median turnaround time from manufacturer recall initiation to official FDA enforcement publication was **47 days**.

## Visualizations

### Clinical Root Causes by FDA Hazard Classification
![Recall Categories by Class](recall_categories_by_class.png)

### Median FDA Recall Reporting Lag (2015–2025)
![Reporting Lag Trend](reporting_lag_trend.png)

## Repository Structure
- `load_data.py` — Parses raw openFDA JSON into SQLite.
- `clean_recalls.sql` — SQL transformation script creating the `cleaned_recalls` table.
- `analyze_recalls.py` — Generates summary metrics and Matplotlib charts.
