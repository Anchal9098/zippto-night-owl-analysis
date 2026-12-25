# CFO Decision Memo: Zippto Night-Owl Delivery (00:00–03:59 IST)

**To:** Chief Financial Officer  
**From:** Analytics & Data Science  
**Date:** December 25, 2026  
**Subject:** Viability of Midnight Grocery Delivery & Free-Delivery Experiment Readout

---

## Executive Decision
**Do NOT roll out free midnight delivery universally, and do NOT scale night hours blindly.** Keep night delivery **selectively** (gating **Bengaluru** on store-night utilization), pause or trim night slots in loss-heavy markets like **Gurugram**, and replace blanket fee waivers with minimum-order thresholds.

---

## 3 Pieces of Evidence

### 1. Unit Economics Fail at Night
* **Day operations** generate **+₹96.85** CM/order.
* **Night operations** lose **-₹21.61** CM/order (**-₹6.36 lakh** total night CM loss), dragged down by **₹20.61 lakh** in fixed night store costs.
* **City divergence:** **Bengaluru** is near break-even (**-₹1.94**/order), whereas **Gurugram** burns **-₹50.67**/order.

### 2. Free-Delivery Lift Is Novelty, Not Habit
* **Clean randomization (SRM passed):** 21,098 (`free_delivery`) vs 20,902 (`control`) users ($\chi^2 = 0.915, p = 0.3389$).
* **Headline lift:** Night orders/user rose **+14.85%** (`0.7467` vs `0.6501`, diff `+0.0966`, 95% CI `[+0.0670, +0.1262]`, $p = 1.66 \times 10^{-10}$).
* **No habit or basket expansion:** Night conversion rate was flat (`21.53%` vs `21.18%`, `+1.67%`, $p = 0.3773$) and night AOV was flat (`₹475.54` vs `₹474.54`, `+0.21%`, $p = 0.7072$).
* **Novelty decay:** Weekly order lift collapsed from **+36.57%** in Week 1 to **-0.03%** in Week 8.

### 3. Steep Margin Sacrifice
* Variable contribution margin per assigned user fell **-30.96%** (`₹40.30` in `control` → `₹27.82` in `free_delivery`, diff `-₹12.48`, 95% CI `[-₹14.16, -₹10.80]`, $p = 5.50 \times 10^{-48}$).

---

## Key Risks & Caveats
1. **Churn risk:** Abruptly closing night slots may alienate high-frequency customers.
2. **Spillover:** Cutting night availability could reduce daytime ordering from the same cohort.
3. **Unassigned data:** **452** launch orders had missing (`NaN`) experiment assignments and were excluded from the A/B readout.