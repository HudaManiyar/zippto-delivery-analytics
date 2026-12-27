# Zippto Night Owl · Are late-night orders making or losing money?

**Huda Maniyar** · India AI Open, Round 2 · Data Analyst (Build)

[Open the live dashboard](https://zippto-night-owl-huda.streamlit.app/) · [Read the final report (PDF)](docs/Zippto_Night_Owl_Report.pdf) · [View all 12 answers and SQL queries](docs/business_answers.md)

Zippto started delivering groceries from midnight to 4 AM in four cities. It randomly offered free night delivery to about half its customers. I wanted to find out whether night orders covered their costs and whether the extra orders from free delivery made up for the fees Zippto gave up.

**Night delivery lost ₹6.32 lakh in contribution over eight weeks.** I recommend bringing back the ₹25 fee and reviewing which stores should stay open at night. Even if everyone paid, I estimate Zippto would still have lost about ₹3.68 lakh over the same period.

[![Night Owl dashboard showing 29,343 night orders, a ₹21.52 loss per order, weekly demand and contribution by city](docs/night-owl-dashboard.jpg)](https://zippto-night-owl-huda.streamlit.app/)

## What I found

| Since launch | Night | Day |
|---|---:|---:|
| Delivered orders | 29,343 | 144,383 |
| Average order value | ₹475.08 | ₹575.30 |
| Contribution per order | −₹21.52 | +₹97.17 |
| Delivered on time | 80.31% | 66.58% |
| Share of order value refunded | 2.72% | 1.81% |

- **Store costs explain the loss.** After rider and packaging costs, each night order left ₹48.71 on average. The cost of keeping stores open came to ₹70.23 per order. Bengaluru had almost twice as many night orders as Hyderabad to cover the same store bill.
- **Free delivery brought in more orders.** Across 42,000 assigned customers, the free group placed 14.85% more night orders per person. But Zippto kept ₹12.48 less per assigned customer before shared store costs. The gap in orders narrowed over the eight weeks.
- **Customers came back.** Of 8,968 night buyers, 85.72% ordered at night at least twice. The experiment tested the fee waiver, so it cannot tell us whether launching night delivery created a lasting habit.

The data cover 3 August to 22 November 2026. The table uses cleaned, delivered orders from 28 September onwards. Night starts at midnight and ends just before 4 AM IST. All other times count as day.

## Explore the results

On the [dashboard](https://zippto-night-owl-huda.streamlit.app/), select **Night** and open **Profitability** to see where the money goes. Try switching between Bengaluru and Hyderabad, then scroll to **Explore the breakdown** to compare stores and weeks.

The pricing scenarios use all eight weeks of night orders and respond only to the city filter. The full A/B comparison on **Experiment** keeps everyone in their assigned group, including customers who never ordered.

| What to review | Where to find it |
|---|---|
| Cleaning decisions and row counts | [Cleaning audit](docs/cleaning_audit.md) |
| Costs by city and hour | [Unit economics](docs/unit_economics.md) · [DuckDB SQL](sql/unit_economics.sql) |
| The 12 business questions | [Answer table](docs/business_answers.md) · [SQL queries](sql/business_questions.sql) |
| Free delivery, uncertainty and pricing scenarios | [Experiment analysis](docs/experiment_analysis.md) |
| Dashboard code | [Streamlit app](dashboard/app.py) |
| CFO memo and how I used AI | [Final report, pages 1 and 6](docs/Zippto_Night_Owl_Report.pdf) |

## Run the dashboard locally

The dashboard uses the summaries in [dashboard/aggregates](dashboard/aggregates). You can run it without downloading the original CSV files.

I used Python 3.14 on Windows. Open PowerShell in the repository folder and run the following commands.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r dashboard/requirements.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

## Reproduce the analysis

Download the [original Zippto Night Owl dataset (v1.1 ZIP)](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip). Extract the files into a folder named `zippto_data_v1.1` beside the repository. Check that `orders.csv` sits directly inside that folder.

```text
parent folder/
├── zippto_data_v1.1/
│   ├── orders.csv
│   ├── cost_sheet.json
│   └── other original files
└── zippto-delivery-analytics/
    ├── dashboard/
    ├── docs/
    ├── notebooks/
    ├── sql/
    └── src/
```

Using the environment above, install the analysis packages from the repository folder.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Open the notebooks in VS Code with the Jupyter extension, select the `.venv` kernel and run each notebook from top to bottom in this order.

1. [Explore the data](notebooks/01_exploratory_data_analysis.ipynb)
2. [Clean orders and link refunds](notebooks/02_data_cleaning.ipynb)
3. [Calculate unit economics](notebooks/03_unit_economics.ipynb)
4. [Answer the 12 questions](notebooks/04_business_questions.ipynb)
5. [Analyse the free delivery experiment](notebooks/05_experiment_analysis.ipynb)

The cleaning step saves 316,981 deliveries and 10,005 linked refunds separately in `data/processed/`. The raw files stay unchanged. To run the SQL directly, run `sql/unit_economics.sql` first, followed by `sql/business_questions.sql` in the same DuckDB session from the repository folder.

To rebuild the dashboard summaries after cleaning, run the following command. It replaces the generated files in `dashboard/aggregates/`.

```powershell
.\.venv\Scripts\python.exe src/prepare_dashboard_data.py
```
