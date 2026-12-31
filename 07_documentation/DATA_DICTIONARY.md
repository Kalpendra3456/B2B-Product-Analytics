# Bloom Studio | Data dictionary and report gallery

[Dashboard](../05_power_bi/BloomStudio.pbix) · [SQL transformation](../03_sql/analysis.sql) · [Experiment results](../02_data/processed/results.csv)

All records are synthetic. One workspace is one randomized unit. Signup is day zero. The reporting cutoff is August 5, 2026.

## Source tables

| File | Field | Definition |
|---|---|---|
| workspaces.csv | account | Unique workspace ID and join key |
| | signup | Signup date in ISO format |
| | segment, channel | Company size and acquisition source |
| | arm | Assigned experience, A Standard or B Guided |
| events.csv | account | Workspace that triggered the event |
| | event | import, share, subscribe, ticket or use |
| | day | Days since signup |

## Derived tables

The SQL left join preserves workspaces without events. Each metrics.csv row contains the assignment fields plus the columns below. Flags are 1 when an event occurred within the window and 0 otherwise.

| Field | Interpretation |
|---|---|
| cohort | Signup year and month |
| imported, activated | Imported data or shared a project respectively on days 0–6 |
| ticket | Contacted support on days 0–6 |
| paid | Subscribed on days 0–29 |
| week1, week2, week3, week4 | Usage on days 7–13, 14–20, 21–27 and 28–34 respectively |

In results.csv, Outcome names the binary metric. Standard and Guided are fractions of all assigned workspaces in each arm. Lift pp is 100 times Guided minus Standard, with Low pp and High pp as 95% confidence limits in percentage points. The p value tests a zero difference using a two-sided pooled proportions test.

## Power BI pages

The portfolio export includes a shared navigation banner. The standalone file uses the Bloom tabs.

![Activation funnel](../06_dashboard_previews/Activation.png)

![Experiment effects and guardrail](../06_dashboard_previews/Decision.png)

![Weekly retention by cohort](../06_dashboard_previews/Retention.png)
