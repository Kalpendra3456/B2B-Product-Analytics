 # B2B Product Analytics

**Should Bloom roll out guided onboarding?** Keep standard onboarding while the product team investigates support demand. In a simulated experiment with 12,000 workspaces, guided onboarding helped 65 more teams per 1,000 share a project. It also led 26 more teams per 1,000 to contact support, above the assumed limit of 10.

[Power BI report](05_power_bi/BloomStudio.pbix) | [Business brief](01_business_overview/brief.md) | [Recommendations](08_business_insights/decision.md)

![Activation and support outcomes by onboarding experience](06_dashboard_previews/Decision.png)

## Experiment results

| Outcome | Standard (6,022) | Guided (5,978) | Difference (pp) | 95% interval (pp) |
|---|---:|---:|---:|---:|
| First-week sharing | 36.72% | 43.19% | +6.48 | +4.73 to +8.23 |
| First-week support contact | 7.36% | 10.00% | +2.65 | +1.64 to +3.65 |
| Subscription within 30 days | 11.72% | 14.89% | +3.16 | +1.95 to +4.38 |
| Week-four activity | 25.44% | 30.01% | +4.57 | +2.97 to +6.17 |

Differences use unrounded rates in percentage points. Subscription and week-four activity are exploratory. The simulation uses different event probabilities for each group.

## Explore the project

| Resource | Purpose |
|---|---|
| [Source data](02_data/raw/) and [results](02_data/processed/) | Workspace assignments, event history and outcomes |
| [SQLite analysis](03_sql/analysis.sql) | Calculate one record per workspace, including those without events |
| [Python analysis](04_python/experiment.py) | Simulate events and estimate treatment effects |
| [Power BI project](05_power_bi/BloomStudio/BloomStudio.pbip) | Inspect the report and semantic model |
| [Dashboard gallery](06_dashboard_previews/) | Review activation, experiment and retention pages |
| [Data dictionary](07_documentation/DATA_DICTIONARY.md) | Check fields, denominators and observation windows |

## Reproduce the analysis

Open the saved PBIX in Power BI Desktop for the embedded snapshot. To regenerate the data, editable Power BI project and statistical chart, run these commands from a clean working copy.

    python -m pip install -r requirements.txt
    python 04_python/build.py
    python 04_python/preview.py

The build rewrites generated CSVs and PBIP definitions. Open the generated PBIP and refresh it to load the snapshot. Recheck narrative labels if you change the assumptions. Rebuilding leaves the saved PBIX unchanged.
