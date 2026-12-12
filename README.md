# Olist Retail & E-commerce Performance Capstone

## Project brief

**Stakeholders:** Chief Commercial Officer and Head of Logistics  
**Business question:** Which categories, regions, and customer segments drive delivered GMV, and where should Olist focus retention, payment, and delivery improvements?  
**Decision informed:** Prioritize a measured retention pilot and regional delivery-SLA review, while evaluating payment promotions only with a controlled test and margin data.

This project uses Olist's Brazilian public e-commerce dataset to examine sales, delivery performance, customer recency/frequency/monetary value (RFM), and payment behavior. Revenue and delivery analysis is limited to delivered order items. The source is a denormalized export, so duplicate order-item rows introduced by payment joins are removed before analysis.

### Analytical questions and success measures

1. Which product categories and states contribute the most delivered GMV? **Measure:** GMV (`price + freight`) and distinct delivered orders by category/state.
2. Is delivered GMV growing or declining month to month? **Measure:** monthly GMV and SQL `LAG` month-over-month change.
3. Where are deliveries most often late? **Measure:** late-delivery percentage and mean delivery days by state; use **<8% late** as a proposed RJ/BA pilot target, not a result already achieved.
4. Which customer groups warrant retention attention? **Measure:** RFM customer counts, historical spend, and controlled-holdout incremental reactivation/GMV before scaling.
5. Does payment method associate with order payment value? **Measure:** order-level comparison with a stated test; success for any promotion must be incremental contribution margin in an experiment, not a larger observational mean.

Capstone analysis success means these measures are reproducible from the cleaned database, definitions are explicit, and the recommendations identify what must be tested before rollout.

## Key findings

The figures below are calculated from the cleaned order-item data and are descriptive, not causal:

- The cleaned dataset contains **95,122 delivered orders** and **BRL 15.22M** in item-plus-freight GMV.
- São Paulo contributes about **37.4%** of GMV; its late-delivery rate is **5.73%**.
- Late delivery is higher in Rio de Janeiro (**13.01%**) and Bahia (**13.74%**) than the national rate (**7.89%**).
- The quartile-based RFM analysis identifies **22,583 at-risk big spenders** with **BRL 6.03M** historical GMV and mean recency of about **363 days**. This segment is a targeting hypothesis, not a validated churn label.
- Among single-method orders, mean credit-card payment value is **BRL 166.14** versus **BRL 144.34** for boleto (Welch difference **BRL 21.80**, 95% CI **18.36–25.24**, *p* < 0.001). This observational association does not establish causality or profit impact.

See [reports/executive_summary.md](reports/executive_summary.md), [reports/executive_summary.pdf](reports/executive_summary.pdf), and [reports/stakeholder_summary.xlsx](reports/stakeholder_summary.xlsx) for the stakeholder outputs.

**Presentation recording:** [Watch the live demo](reports/recording_presentation/live_recording_presentation.web.mp4). An original high-resolution copy is also kept as `live_recording_presentation.mp4`.

## Tools and repository structure

- Python, pandas, NumPy, SciPy, Matplotlib, Seaborn, SQLite, Jupyter, and openpyxl

```text
plp-capstone-a-swaleh-rama/
├── README.md
├── requirements.txt
├── data/README.md
├── data/olist_dashboard_export.csv
├── src/cleaning.py
├── notebooks/01_cleaning.ipynb
├── notebooks/02_eda.ipynb
├── notebooks/03_analysis.ipynb
├── sql/queries.sql
└── reports/
    ├── executive_summary.md
    ├── executive_summary.pdf
    ├── dashboard.png
    ├── slides.pdf
    ├── stakeholder_summary.xlsx
    └── recording_presentation/
        ├── index.html
        ├── live_recording_presentation.web.mp4
        └── live_recording_presentation.mp4
```

**Live dashboard:** [Olist E-Commerce — Commercial & Logistics Performance](https://datastudio.google.com/reporting/acbe49d8-d3d2-4867-917b-17722c33058c). It includes KPI cards, a monthly GMV trend, category and state breakdowns, and date/state/payment filters. [dashboard.png](reports/dashboard.png) is the static visual.

**Author:** A. Swaleh Rama

## Run guide

1. Use Python 3.10 or later. From this folder, install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

2. Obtain the source dataset from the source listed in [`data/README.md`](data/README.md). Place it at `data/olist_raw.csv` (this filename is ignored by Git), or use the original CSV one folder above this capstone folder if working in the supplied workspace.
3. Start Jupyter in this folder and run the notebooks in order:

   ```bash
   jupyter notebook
   ```

   Run `notebooks/01_cleaning.ipynb` first. It writes `olist_capstone.db` at this project root. Then run `02_eda.ipynb` and `03_analysis.ipynb`.
4. The final cell in `notebooks/03_analysis.ipynb` refreshes the dashboard export and stakeholder workbook from the cleaned database.

The notebooks were validated in Python 3.13. Their saved outputs contain aggregate results and charts only; no customer-level pseudonyms are displayed.

## Demo Day plan

The six-slide deck supports a **10-minute presentation**: approximately seven minutes for the business story and recommendations, followed by three minutes to walk through the cleaning function, one SQL query, and the statistical test. Reserve the following **five minutes** for panel questions. Arrive or log in ten minutes before the assigned slot.

Raw data and SQLite databases are excluded from version control. The supplied source CSV is about 56 MB and is intentionally not copied into this package.

## Limitations

The data ends in August 2018 and does not include marketing spend, margins, returns, or controlled experiments. Delivery and payment relationships are descriptive. Customer keys are pseudonymous, not anonymous, are generated for local RFM work only, and are not included in published aggregate outputs.
