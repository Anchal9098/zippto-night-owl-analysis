from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Zippto Night-Owl Dashboard", layout="wide")

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "cleaned"

def load_table(stem: str) -> pd.DataFrame:
    pq = CLEAN / f"{stem}.parquet"
    csv = CLEAN / f"{stem}.csv"
    if pq.exists():
        return pd.read_parquet(pq)
    if csv.exists():
        return pd.read_csv(csv)
    raise FileNotFoundError(f"Missing {stem}.parquet or .csv in {CLEAN}")

orders = load_table("dashboard_orders_launch")
m2 = load_table("m2_unit_economics")
novelty = pd.read_csv(CLEAN / "m4_novelty_by_week.csv")

# Normalize helper columns
if "is_night" in orders.columns:
    orders["period"] = orders["is_night"].map({True: "Night", False: "Day"})
if "week" not in orders.columns and "created_at_ist" in orders.columns:
    ts = pd.to_datetime(orders["created_at_ist"], errors="coerce")
    launch = pd.Timestamp("2026-09-28", tz=ts.dt.tz)
    orders["week"] = ((ts - launch).dt.days // 7) + 1

# Sidebar slicers
st.sidebar.header("Filters")
cities = sorted(orders["city_clean"].dropna().unique().tolist())
sel_cities = st.sidebar.multiselect("City", cities, default=cities)

periods = ["Day", "Night"]
sel_periods = st.sidebar.multiselect("Hour Band", periods, default=periods)

weeks = sorted(orders["week"].dropna().unique().tolist())
sel_weeks = st.sidebar.multiselect("Week", weeks, default=weeks)

exp_vals = sorted(orders["experiment_group"].fillna("Unassigned").unique().tolist())
sel_exp = st.sidebar.multiselect("Experiment Group", exp_vals, default=exp_vals)

f = orders[
    orders["city_clean"].isin(sel_cities)
    & orders["period"].isin(sel_periods)
    & orders["week"].isin(sel_weeks)
    & orders["experiment_group"].fillna("Unassigned").isin(sel_exp)
].copy()

# KPI cards
total_orders = f["order_id"].nunique()
net_gmv = f["gmv"].sum() - f["discount"].fillna(0).sum()
aov = f["gmv"].mean() if len(f) else 0.0
cm_total = (
    f["net_revenue"].sum() - f["variable_cost"].sum()
    if {"net_revenue", "variable_cost"}.issubset(f.columns)
    else 0.0
)
cm_per_order = cm_total / total_orders if total_orders else 0.0
on_time_pct = (
    (f["delivered_minutes"] <= f["promised_minutes"]).mean() * 100
    if {"delivered_minutes", "promised_minutes"}.issubset(f.columns) and len(f)
    else 0.0
)
cust_orders = f.groupby("customer_id")["order_id"].nunique()
repeat_rate = (cust_orders >= 2).mean() * 100 if len(cust_orders) else 0.0

st.title("Zippto Night-Owl Delivery — Executive Dashboard")
c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Orders", f"{total_orders:,}")
c2.metric("Net GMV", f"₹{net_gmv:,.0f}")
c3.metric("AOV", f"₹{aov:,.2f}")
c4.metric("CM / Order", f"₹{cm_per_order:,.2f}")
c5.metric("On-Time %", f"{on_time_pct:.1f}%")
c6.metric("Repeat Rate", f"{repeat_rate:.1f}%")

# Bar chart: CM/order by city (Day vs Night)
st.subheader("Contribution Margin / Order by City (Day vs Night)")
m2_plot = m2.copy()
m2_plot["period"] = m2_plot["is_night"].map({True: "Night", False: "Day"})
m2_plot = m2_plot[m2_plot["city_clean"].isin(sel_cities) & m2_plot["period"].isin(sel_periods)]
pivot_cm = m2_plot.pivot(index="city_clean", columns="period", values="cm_per_order")
st.bar_chart(pivot_cm)

# Line chart: Weekly novelty decay
st.subheader("Experiment Novelty Check: Night Orders / User by Week")
if {"ctrl_per_user", "free_per_user"}.issubset(novelty.columns):
    idx_col = "week" if "week" in novelty.columns else novelty.columns[0]
    nov_plot = novelty.set_index(idx_col)[["ctrl_per_user", "free_per_user"]]
    st.line_chart(nov_plot)
else:
    st.dataframe(novelty)

# Drill-down table: City -> Hour -> Week
st.subheader("Drill-Down: City → Hour → Week")
drill = (
    f.groupby(["city_clean", "hour_ist", "week"], dropna=False)
    .agg(
        orders=("order_id", "nunique"),
        gmv=("gmv", "sum"),
        aov=("gmv", "mean"),
    )
    .reset_index()
    .sort_values(["city_clean", "week", "hour_ist"])
)
st.dataframe(drill, use_container_width=True)