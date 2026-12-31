# B2B Product Analytics

**Bloom | Onboarding, activation and retention**  
Python · SQLite · Power BI · DAX · A/B testing

[Power BI report](05_power_bi/BloomStudio.pbix) · [SQL analysis](03_sql/analysis.sql) · [Python experiment](04_python/experiment.py) · [Data dictionary](07_documentation/DATA_DICTIONARY.md) · [Results](02_data/processed/results.csv)

## Should Bloom roll out guided onboarding?

**Hold the rollout and simplify the checklist.** In a simulated test of 12,000 workspaces, guided onboarding helped about **65 more teams per 1,000** share a project in their first week. It also led **26 more teams per 1,000** to contact support. The proposed limit was 10.

![Power BI decision page comparing activation, subscriptions, weekly activity and support contact](06_dashboard_previews/Decision.png)

## Experiment results

Each workspace received either standard onboarding or a guided checklist. The analysis includes every assigned workspace, even those with no recorded events.

| Outcome | Standard · 6,022 | Guided · 5,978 | Change (pp) | 95% interval (pp) |
|---|---:|---:|---:|---:|
| Shared a project in the first 7 days | 36.72% | 43.19% | +6.48 | +4.73 to +8.23 |
| Contacted support in the first 7 days | 7.36% | 10.00% | +2.65 | +1.64 to +3.65 |
| Subscribed within 30 days | 11.72% | 14.89% | +3.16 | +1.95 to +4.38 |
| Active in week 4 | 25.44% | 30.01% | +4.57 | +2.97 to +6.17 |

Changes are guided minus standard in percentage points (pp), calculated before rounding. Even the lower estimate for the increase in support contact, **1.64 pp**, exceeds the assumed **1 pp** limit. Subscription and retention are exploratory outcomes.

[View the confidence interval chart](06_dashboard_previews/Experiment.png) · [Read the business brief](01_business_overview/brief.md)

## Power BI dashboard

### Activation funnel

Of the 8,398 teams that imported data, **3,605 did not share a project** in their first week. Use the company size and acquisition filters to see where teams stop between import and sharing. The funnel combines both experiment groups.

![Activation funnel showing signups, imports, project sharing and subscriptions](06_dashboard_previews/Activation.png)

### Retention by signup cohort

Weekly activity fell from **4,373 workspaces in week 1** to **3,326 in week 4**. Each week counts workspaces with at least one use event. A team can skip a week and return later, so a missed week alone does not establish churn.

![Weekly activity by onboarding experience, signup month and acquisition channel](06_dashboard_previews/Retention.png)

The screenshots include portfolio navigation. The standalone [Power BI report](05_power_bi/BloomStudio.pbix) contains the three Bloom pages.

## Data schema

One workspace can generate many events. The SQLite query joins on `account` and collapses events into one set of outcome flags per workspace.

```mermaid
erDiagram
    WORKSPACES ||--o{ EVENTS : generates
    WORKSPACES {
        int account PK
        date signup
        string segment
        string channel
        string arm
    }
    EVENTS {
        int account FK
        string event
        int day
    }
```

| Dataset | One row represents | Rows |
|---|---|---:|
| [Workspaces](02_data/raw/workspaces.csv) | A signup and assigned onboarding experience | 12,000 |
| [Events](02_data/raw/events.csv) | An action and its day relative to signup | 31,385 |
| [Metrics](02_data/processed/metrics.csv) | A workspace with funnel, support and weekly activity flags | 12,000 |
| [Results](02_data/processed/results.csv) | An outcome with group rates, difference, confidence interval and p-value | 4 |

### How the report is built

```mermaid
flowchart LR
    W[Workspaces] --> Q[SQLite left join]
    E[Events] --> Q
    Q --> M[Workspace metrics]
    M --> F[Activation funnel]
    M --> A[Python A/B analysis]
    A --> T[Experiment decision]
    M --> C[Weekly cohorts]
```

The report builder creates three tables. `Funnel` holds one row per workspace, `Trial` holds one row per outcome, and `Cohorts` holds four weekly records per workspace. The retention page uses a distinct count so a workspace contributes only once to the signup total.

```dax
Signups = DISTINCTCOUNT(Cohorts[account])
```

## Methodology and limitations

- **Population** — Synthetic workspaces created from January through June 2026. The observation cutoff is August 5, 2026. Signup is day zero.
- **Measurement** — The [SQL query](03_sql/analysis.sql) retains workspaces with no events and requires 34 days of follow-up. Sharing and support use days 0–6, subscription uses days 0–29, and week 4 covers days 28–34.
- **Statistical checks** — The assignment split is consistent with the intended 50/50 allocation (p = 0.688). The [analysis](04_python/experiment.py) uses two-sided pooled proportion tests and unpooled 95% confidence intervals. No multiple-testing adjustment was applied.
- **Scope** — The simulation uses a fixed seed and different event probabilities by group. The results demonstrate a decision process. They cannot establish real customer impact or profitability.

## Recommended next steps

1. **Support** — Record the checklist step, issue type and handling time for each ticket. The current metric counts affected workspaces and cannot estimate total staff hours.
2. **Product** — Observe the import-to-share step, then simplify the instruction that causes the most confusion.
3. **Analytics** — Test the revised checklist with a fresh cohort. Agree on a minimum useful activation gain and acceptable support burden before enrollment.

[Read the full recommendation](08_business_insights/decision.md)

## Run locally

Open [BloomStudio.pbix](05_power_bi/BloomStudio.pbix) in Power BI Desktop to explore the saved snapshot. To regenerate the CSV files, editable Power BI project and statistical chart, run the following from the repository root in a clean working copy.

```bash
python -m pip install -r requirements.txt
python 04_python/build.py
python 04_python/preview.py
```

The [build script](04_python/build.py) runs the experiment and writes `05_power_bi/BloomStudio/BloomStudio.pbip`. Open that generated file and select **Refresh** to load the embedded data. The [preview script](04_python/preview.py) updates the experiment chart. The saved PBIX and dashboard screenshots remain unchanged.

---

**Kalpendra Yadav** · [GitHub](https://github.com/Kalpendra3456) · [MIT License](LICENSE)
