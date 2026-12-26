# Zippto Night-Owl Delivery Analysis (00:00–03:59 IST)

End-to-end analysis, SQL query reference, A/B experiment readout, and interactive Streamlit dashboard evaluating the unit economics and free-delivery experiment for Zippto's midnight delivery window across **Mumbai, Bengaluru, Gurugram, and Hyderabad**.

## Key Findings
* **Unit Economics:** Day orders generate **+₹96.85** CM/order vs Night orders losing **-₹21.61** CM/order (**-₹6.36 lakh** total night loss after **₹20.61 lakh** fixed night store costs).
* **City Divergence:** **Bengaluru** is near break-even (**-₹1.94**/order), while **Gurugram** burns **-₹50.67**/order.
* **Experiment Readout (M4):** SRM passed (`21,098` vs `20,902`, $\chi^2 = 0.915, p = 0.3389$). Free delivery drove **+14.85%** more night orders/user ($p = 1.66 \times 10^{-10}$), but conversion (`+1.67%, p = 0.377`) and AOV (`+0.21%, p = 0.707`) were flat. Weekly lift decayed from **+36.57%** (Week 1) to **-0.03%** (Week 8) — confirming a **novelty effect** — while variable CM/user fell **-30.96%** ($p = 5.50 \times 10^{-48}$).
* **Recommendation:** Do **not** roll out free midnight delivery universally. Gate night hours selectively by city/store utilization and test minimum-order thresholds instead of blanket fee waivers.

## Repository Structure
* `data/cleaned/` — Persisted cleaned datasets and summary tables (`m1_cleaning_audit.csv`, `m2_unit_economics.csv`, `m3_answers.csv`, `m4_novelty_by_week.csv`, `dashboard_orders_launch.parquet`).
* `notebooks/data_exploration.ipynb` — Full Python/pandas cleaning, unit economics, and experiment pipeline.
* `sql/business_questions.sql` — Reproducible DuckDB / PostgreSQL reference queries for M3 (Q1–Q12).
* `dashboard/app.py` — Interactive Streamlit executive dashboard.
* `reports/` — 1-page CFO Memo (`cfo_memo.md`), Final Report (`final_report.md`), and dashboard screenshots.

## Run Locally
```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
