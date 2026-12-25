---

### 2. Create `reports/final_report.md` (with AI Judgment note)
Paste this into `reports/final_report.md`:

```markdown
# Zippto Night-Owl Delivery — Final Report & AI Judgment

## 1. Executive Verdict
Keep midnight delivery (00:00–03:59 IST) **selectively**, pause/trim loss-heavy slots in **Gurugram**, and do **not** roll out universal free delivery at night.

## 2. Data Quality & Cleaning Summary (M1)
* **Exact duplicates removed:** 1,133 rows (`340,249` → `339,116`).
* **Duplicate `order_id`s deduplicated:** Kept latest `created_at_ist` per `order_id`.
* **City normalization:** Unified aliases across all 4 cities (`Mumbai`/`Bombay`, `Bengaluru`/`Bangalore`/`Blr`, `Gurugram`/`Gurgaon`, `Hyderabad`/`Hyd`).
* **Timezone handling:** Converted `101,790` UTC timestamp rows to `Asia/Kolkata` (IST) and defined Night as `00:00–03:59 IST`.
* **Outputs persisted:** Saved to `data/cleaned/` (`m1_cleaning_audit.csv`, `orders_dedup.parquet`, `orders_delivered_clean.parquet`, `orders_refunds.parquet`).

## 3. Unit Economics (M2)
* **Day CM/order:** **+₹96.85**
* **Night CM/order:** **-₹21.61** (**-₹6.36 lakh** total night CM loss, including **₹20.61 lakh** allocated fixed night store costs covering zero-order store-nights).
* **City highlights (Night):** Bengaluru **-₹1.94**/order vs Gurugram **-₹50.67**/order.

## 4. Business Questions (M3)
All 12 answers (Q1–Q12) are frozen in `data/cleaned/m3_answers.csv`, with matching DuckDB/PostgreSQL query definitions in `sql/business_questions.sql`.

## 5. Free-Delivery Experiment & Novelty Check (M4)
* **SRM Check:** `free_delivery = 21,098`, `control = 20,902` ($\chi^2 = 0.915, p = 0.3389$). Randomization is valid.
* **Night Conversion Rate:** `0.2118` (ctrl) vs `0.2153` (free) | `+1.67%` | $p = 0.3773$ (not significant).
* **Night Orders / User:** `0.6501` (ctrl) vs `0.7467` (free) | `+14.85%` | 95% CI `[+0.0670, +0.1262]` | $p = 1.66 \times 10^{-10}$.
* **Night Variable CM / User:** `₹40.30` (ctrl) vs `₹27.82` (free) | `-30.96%` | 95% CI `[-₹14.16, -₹10.80]` | $p = 5.50 \times 10^{-48}$.
* **Night AOV:** `₹474.54` (ctrl) vs `₹475.54` (free) | `+0.21%` | $p = 0.7072$ (flat).
* **Novelty Decay:** Order lift dropped from **+36.57%** (Week 1) → **+27.19%** (Week 2) → **+12.05%** (Week 3) → **+14.42%** (Week 4) → **+10.19%** (Week 5) → **+12.51%** (Week 6) → **+7.47%** (Week 7) → **-0.03%** (Week 8).

## 6. Dashboard (M5)
Built with Streamlit (`dashboard/app.py`) featuring slicers for City, Day/Night, Week, and Experiment Group, KPI cards, City Day-vs-Night CM/order bar chart, weekly novelty decay line chart, and City → Hour → Week drill-down table.
* Screenshots: `reports/dashboard_overview.png`, `reports/dashboard_gurugram_night.png`.

## 7. AI Judgment Note (M7)
* **Where AI helped:** Scaffolding the idempotent pandas cleaning pipeline, DuckDB/PostgreSQL SQL templates, Welch's t-test/SRM checks, and the Streamlit dashboard layout.
* **How I verified it:** Cross-checked all outputs against raw CSVs (`orders.csv`, `stores.csv`, `cost_sheet.json`), logged before/after row counts, and persisted intermediate artifacts to `data/cleaned/`.
* **One error caught & fixed:** The initial AI cleaning draft only mapped lowercase `bengaluru`/`mumbai`/`gurugram` and missed `Bombay` (14,733 rows), `Blr` (10,853), and `Hyd` (8,432), assumed the experiment column was named `variant` instead of `experiment_group`, and only dropped exact duplicates while `2,413` duplicate `order_id` rows remained. Catching and fixing these prevented skewed city margins and broken joins.